# 08 — Contratos Iniciais de Integração e Eventos

Versão dos contratos: **v1 (rascunho)**. A fonte da verdade será `contracts/` (JSON Schema),
validada por testes de contrato no backend e no simulador.

## 1. Princípios

1. **API versionada por caminho:** `/api/v1/...`. Mudanças incompatíveis criam `v2`.
2. **Idempotência:** toda criação via integração aceita `Idempotency-Key`; leituras são deduplicadas pela chave natural.
3. **Aceite assíncrono:** ingestão responde `202 Accepted` com `batch_id`; o processamento ocorre no worker.
4. **Falha parcial explícita:** registros inválidos são rejeitados individualmente e reportados no status do lote.
5. **Tempo:** ISO 8601 com fuso (`2026-03-04T03:15:00Z`); registros sem fuso são rejeitados.
6. **Unidades explícitas e conversões controladas** *(decisão Q7)*: cada leitura informa `unit`; somente as unidades listadas no contrato são aceitas; o processamento converte para a unidade canônica (L/s, mca, m³, m) com fatores documentados e testados.
7. **Erros:** formato *Problem Details* (RFC 9457).
8. **Referência a dispositivos:** por `code` externo (código do cadastro da organização), não por UUID interno.

## 2. Autenticação de integrações

```
Authorization: Bearer hv_live_<prefix>_<secret>
```

- Chave criada pelo Admin da Organização com escopos (`ingestion:write`, `infrastructure:write`).
- O servidor guarda apenas o hash; o prefixo identifica a chave em logs.
- A organização é derivada da chave — nunca do payload.
- *Rate limit* por chave.

## 3. API de ingestão

### 3.1 `POST /api/v1/ingestion/readings` — lote de leituras

Limites iniciais: até **10.000** leituras e **5 MB** por requisição.

```http
POST /api/v1/ingestion/readings
Authorization: Bearer hv_live_ab12_...
Idempotency-Key: sim-small-2026-03-04T03:00Z-part-0007
Content-Type: application/json
```

```json
{
  "source": "simulator",
  "readings": [
    {
      "device_type": "sensor",
      "device_code": "SNS-007-FLOW-IN-01",
      "measurement": "flow",
      "ts": "2026-03-04T03:15:00Z",
      "value": 42.7,
      "unit": "L/s"
    },
    {
      "device_type": "meter",
      "device_code": "HID-0048213",
      "measurement": "cumulative_volume",
      "ts": "2026-03-04T03:00:00Z",
      "value": 1834.215,
      "unit": "m3"
    }
  ]
}
```

| Campo | Tipo | Regras |
|-------|------|--------|
| `source` | enum | `simulator`, `scada`, `ami`, `manual`, `other` |
| `device_type` | enum | `sensor`, `meter` |
| `device_code` | string (1–64) | Deve existir no cadastro da organização (validado no processamento) |
| `measurement` | enum | `flow`, `pressure`, `level`, `cumulative_volume` |
| `ts` | datetime com fuso | Não pode estar mais de 5 min no futuro (tolerância configurável). O modo *live* do simulador respeita esta regra; períodos acelerados são enviados apenas como *backfill* do passado |
| `value` | número finito | `NaN`/`Infinity` rejeitados |
| `unit` | enum | `L/s`, `m3/h`, `mca`, `kPa`, `bar`, `m`, `m3`, `L` (compatível com `measurement`) |

**Resposta `202 Accepted`**

```json
{
  "batch_id": "0193f6e2-7c1a-7b3e-9f10-2d4c8a1b5e77",
  "status": "accepted",
  "received_count": 2,
  "status_url": "/api/v1/ingestion/batches/0193f6e2-7c1a-7b3e-9f10-2d4c8a1b5e77"
}
```

**Idempotência:** repetir a mesma `Idempotency-Key` com o mesmo corpo retorna a resposta original (`200`);
com corpo diferente retorna `409 Conflict`.

| Código | Situação |
|--------|----------|
| 202 | Lote aceito para processamento |
| 200 | Repetição idempotente de lote já aceito |
| 400 / 422 | Corpo malformado ou fora do esquema (lote inteiro) |
| 401 / 403 | Chave ausente, inválida, revogada ou sem escopo |
| 409 | `Idempotency-Key` reutilizada com corpo diferente |
| 413 | Lote acima do limite |
| 429 | *Rate limit* |

### 3.2 `POST /api/v1/ingestion/files` — arquivo de leituras

`multipart/form-data` com `file` (CSV ou Parquet) e `format`. Colunas obrigatórias iguais aos campos
de leitura acima. O arquivo é gravado no object storage e processado em partes pelo worker.
Uso principal: *backfill* histórico do simulador.

### 3.3 `GET /api/v1/ingestion/batches/{batch_id}` — status do lote

```json
{
  "batch_id": "0193f6e2-7c1a-7b3e-9f10-2d4c8a1b5e77",
  "status": "processed_with_errors",
  "received_count": 10000,
  "accepted_count": 9971,
  "duplicate_count": 21,
  "rejected_count": 8,
  "errors_sample": [
    { "record_index": 512, "code": "DEVICE_NOT_FOUND", "message": "device_code 'SNS-999' não cadastrado" },
    { "record_index": 7310, "code": "OUT_OF_PHYSICAL_RANGE", "message": "pressure 412 mca acima de valid_max 120" }
  ],
  "errors_url": "/api/v1/ingestion/batches/0193f6e2-.../errors"
}
```

`status`: `accepted` → `processing` → `processed` | `processed_with_errors` | `failed`.

> Nota: leituras fora da faixa física são **armazenadas com `quality = bad`** quando o dispositivo existe
> (são evidência de falha de sensor) e reportadas como aviso; somente registros não interpretáveis são rejeitados.

### 3.4 `POST /api/v1/infrastructure/imports` — cadastro em lote

GeoJSON `FeatureCollection` por tipo de ativo (`sectors`, `reservoirs`, `pipe_segments`, `meters`, `sensors`).
Operação *upsert* por `code`. Exemplo de *feature* de sensor:

```json
{
  "type": "Feature",
  "geometry": { "type": "Point", "coordinates": [-37.5000, -10.7000] },
  "properties": {
    "code": "SNS-007-FLOW-IN-01",
    "kind": "flow",
    "role": "sector_inlet",
    "sector_code": "SET-007",
    "pipe_segment_code": "TRC-042",
    "unit": "L/s",
    "valid_min": 0,
    "valid_max": 250
  }
}
```

> As coordenadas acima são **ilustrativas**. As coordenadas do cenário são inteiramente sintéticas, geradas
> dentro de uma área definida na F2 sem núcleo urbano real, conforme a decisão A2
> ([PRD §7.1.2](02-prd-v1.md#712-representação-geográfica-decisão-a2-2026-12-18)).

### 3.5 `POST /api/v1/incidents/imports` — histórico de ocorrências *(planejado, F6)*

Importação em lote de incidentes e ordens de serviço **históricos** (com custos, tempos e resultado de
verificação), usada pelo simulador para carregar os 12 meses de histórico do cenário. Mesmas regras de
autenticação, idempotência e falha parcial dos demais contratos. O esquema detalhado será definido na F6,
junto com o módulo de incidentes.

## 4. Eventos de domínio

### 4.1 Envelope

Inspirado em [CloudEvents 1.0](https://cloudevents.io/), para que a migração futura para Kafka
não altere os contratos.

```json
{
  "specversion": "1.0",
  "id": "0193f6e3-0a44-7d2b-8c55-6e9f3a2b1c00",
  "type": "hidrovia.detection.suspicion.raised",
  "source": "hidrovia/detection",
  "time": "2026-03-09T04:10:12Z",
  "subject": "suspicion/0193f6e3-0a40-7aa1-b2c3-1f2e3d4c5b6a",
  "dataschema": "contracts/events/detection.suspicion.raised/v1.json",
  "organizationid": "0193f000-0000-7000-8000-000000000001",
  "correlationid": "0193f6e2-7c1a-7b3e-9f10-2d4c8a1b5e77",
  "data": { }
}
```

- `organizationid` e `correlationid` são extensões. `correlationid` liga a cadeia (lote → detecção → suspeita → incidente).
- Garantia de entrega: **pelo menos uma vez**. Consumidores **devem ser idempotentes** (deduplicar por `id`).
- Ordem garantida apenas por `subject` (agregado).
- Eventos são publicados via **outbox transacional** ([ADR-0004](adr/0004-processamento-assincrono.md)).
- Eventos **não carregam dados pessoais**; trazem identificadores e dados operacionais.

### 4.2 Catálogo inicial

| Tipo | Produtor | Consumidores | Quando |
|------|----------|--------------|--------|
| `hidrovia.ingestion.batch.accepted` | ingestion | processing | Lote aceito |
| `hidrovia.telemetry.batch.processed` | processing | detection, analytics | Lote validado e gravado |
| `hidrovia.telemetry.quality_issue.detected` | processing | detection, automation | Lacuna, travamento, fora de faixa etc. |
| `hidrovia.detection.anomaly.detected` | detection | detection (agrupamento) | Anomalia individual |
| `hidrovia.detection.suspicion.raised` | detection | automation, incidents | Nova suspeita |
| `hidrovia.detection.suspicion.updated` | detection | automation | Confiança/estimativa mudou de forma relevante |
| `hidrovia.detection.suspicion.dismissed` | detection (acionado pela triagem em incidents, via interface pública) | analytics, prediction | Triagem descartou (rótulo negativo fraco) |
| `hidrovia.incidents.incident.created` | incidents | automation, analytics | Incidente aberto |
| `hidrovia.incidents.incident.status_changed` | incidents | automation, analytics | Transição de estado |
| `hidrovia.incidents.work_order.created` | incidents | automation | OS criada |
| `hidrovia.incidents.work_order.completed` | incidents | detection, prediction, analytics | OS concluída com resultado |
| `hidrovia.prediction.risk_scores.updated` | prediction | geospatial, automation | Novo cálculo de risco |
| `hidrovia.automation.notification.sent` | automation | — (auditoria) | Notificação enviada |

### 4.3 Exemplos de `data`

**`hidrovia.detection.suspicion.raised`**

```json
{
  "suspicion_id": "0193f6e3-0a40-7aa1-b2c3-1f2e3d4c5b6a",
  "suspected_type": "leak",
  "entity": { "type": "sector", "id": "0193f100-...", "code": "SET-007" },
  "confidence": 0.82,
  "estimated_loss_lps": 3.9,
  "evidence": [
    {
      "signal": "minimum_night_flow",
      "window": { "start": "2026-03-04T00:00:00Z", "end": "2026-03-09T00:00:00Z" },
      "observed": 14.1,
      "expected": 10.2,
      "unit": "L/s",
      "method": "rolling_median_mad"
    }
  ],
  "data_quality": { "status": "good", "issues": [] },
  "model": { "name": "leak-mnf", "version": "1.0.0" }
}
```

**`hidrovia.incidents.work_order.completed`**

```json
{
  "work_order_id": "0193f7aa-...",
  "incident_id": "0193f6f0-...",
  "type": "leak_survey",
  "outcome": "leak_confirmed",
  "confirmed_asset": { "type": "pipe_segment", "code": "TRC-042" },
  "estimated_volume_lost_m3": 1240.0,
  "cost_brl": 3850.00,
  "completed_at": "2026-03-11T16:40:00Z"
}
```

## 5. API interna para o frontend (visão inicial)

Documentada automaticamente via OpenAPI (`/api/v1/docs`). Grupos previstos:

| Grupo | Exemplos |
|-------|----------|
| `auth` | `POST /auth/login`, `POST /auth/refresh`, `POST /auth/logout`, `GET /me` |
| `infrastructure` | `GET/POST/PATCH /sectors`, `/pipe-segments`, `/meters`, `/sensors`, `/reservoirs` |
| `telemetry` | `GET /sensors/{id}/readings?from&to&resolution`, `GET /sectors/{id}/flow` |
| `data-quality` | `GET /data-quality/issues`, `GET /data-quality/summary` |
| `suspicions` | `GET /suspicions`, `GET /suspicions/{id}`, `POST /suspicions/{id}/dismiss`, `/observe`, `/promote` |
| `incidents` | `GET/POST /incidents`, `POST /incidents/{id}/transitions`, `GET /incidents/{id}/timeline` |
| `work-orders` | `GET/POST /work-orders`, `POST /work-orders/{id}/complete` |
| `geo` | `GET /geo/tiles/{layer}/{z}/{x}/{y}.mvt`, `GET /geo/sectors.geojson` |
| `analytics` | `GET /analytics/water-balance`, `GET /analytics/kpis`, `GET /analytics/exports/{report}.csv` |
| `automation` | `GET/POST /alert-rules`, `GET /notifications`, `POST /notifications/{id}/read` |
| `admin` | `GET/POST /users`, `POST /api-keys`, `DELETE /api-keys/{id}`, `GET /audit-log` |

Listagens usam paginação por cursor (`?cursor=&limit=`), filtros explícitos e ordenação estável.
