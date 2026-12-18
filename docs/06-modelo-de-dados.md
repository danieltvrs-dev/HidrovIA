# 06 — Modelo Inicial de Entidades

Modelo **conceitual-lógico** inicial. Tipos e índices finais serão definidos nas migrações (Alembic)
de cada fase. Nomes em inglês (padrão do código).

## 1. Convenções

| Tema | Decisão |
|------|---------|
| Chaves primárias | `id UUID` (UUIDv7, ordenável no tempo, gerado na aplicação) |
| Tenancy | Toda tabela de dados de cliente tem `organization_id UUID NOT NULL` + política RLS ([ADR-0005](adr/0005-multitenancy-rls.md)). Unicidade de códigos de negócio é **por organização**: `UNIQUE (organization_id, code)` |
| Leitura entre módulos | Um módulo não lê tabelas de outro. Exceção controlada: *views* de leitura publicadas no schema do módulo dono (ex.: `infra.v_assets_geo`), usadas por `geospatial` e `analytics` ([C4 §3](05-arquitetura-c4.md#3-estrutura-interna-do-monólito-modular)) |
| Schemas | Um schema PostgreSQL por módulo: `iam`, `infra`, `ingestion`, `telemetry`, `detection`, `prediction`, `incidents`, `automation`, `analytics`, `platform` |
| Tempo | `timestamptz` em UTC; colunas `created_at`, `updated_at` em entidades mutáveis |
| Geometria | PostGIS, SRID 4326 (WGS 84) para armazenamento; cálculos de distância/área com `geography` ou projeção métrica |
| Exclusão | Cadastro usa desativação lógica (`status`/`decommissioned_at`); telemetria nunca é editada, apenas reprocessada |
| Enums | Tipos texto com `CHECK` (evolução mais simples que `ENUM` nativo) |
| Unidades canônicas *(decisão Q7)* | Vazão **L/s**; pressão **mca** (metros de coluna d'água); volume/consumo **m³**; nível **m**. Valores são armazenados sempre na unidade canônica; a unidade original e o fator aplicado ficam rastreáveis pelo lote de ingestão. Conversões acontecem apenas em `shared/units.py`, com tabela de fatores documentada e testada (RNF-26) |
| Origem | Telemetria registra `source` (`simulator`, `api`, `file`) e `batch_id` |

## 2. Visão geral por módulo

```mermaid
flowchart LR
    subgraph iam
        organization; user; role; user_role; api_key; audit_log
    end
    subgraph infra
        sector; reservoir; pipe_segment; meter; sensor
    end
    subgraph ingestion
        ingestion_batch; ingestion_error
    end
    subgraph telemetry
        sensor_reading; meter_reading; data_quality_issue; sector_flow_hourly
    end
    subgraph detection
        detection_run; anomaly; suspicion
    end
    subgraph prediction
        forecast; risk_score
    end
    subgraph incidents
        incident; incident_event; work_order; verification_outcome
    end
    subgraph automation
        alert_rule; notification
    end
    subgraph platform
        outbox_event; job_queue; model_version
    end
```

## 3. Diagramas entidade-relacionamento

### 3.1 Identidade, acesso e cadastro

```mermaid
erDiagram
    ORGANIZATION ||--o{ USER : "possui"
    ORGANIZATION ||--o{ API_KEY : "emite"
    USER ||--o{ USER_ROLE : "tem"
    ROLE ||--o{ USER_ROLE : "atribuído em"
    ORGANIZATION ||--o{ AUDIT_LOG : "registra"

    ORGANIZATION ||--o{ SECTOR : "opera"
    SECTOR ||--o{ PIPE_SEGMENT : "contém"
    SECTOR ||--o{ METER : "contém"
    SECTOR ||--o{ SENSOR : "contém"
    RESERVOIR ||--o{ SECTOR : "abastece"
    SENSOR }o--o| PIPE_SEGMENT : "instalado em"
    SENSOR }o--o| RESERVOIR : "instalado em"

    ORGANIZATION {
        uuid id PK
        text name
        text slug UK
        text timezone
        bool is_simulated
    }
    USER {
        uuid id PK
        uuid organization_id FK
        text email UK
        text password_hash
        text status
        timestamptz last_login_at
    }
    ROLE {
        uuid id PK
        text code UK
        text[] permissions
    }
    API_KEY {
        uuid id PK
        uuid organization_id FK
        text prefix
        text key_hash
        text[] scopes
        timestamptz expires_at
        timestamptz revoked_at
    }
    AUDIT_LOG {
        uuid id PK
        uuid organization_id FK
        uuid actor_id
        text actor_type
        text action
        text entity_type
        uuid entity_id
        jsonb changes
        text request_id
        timestamptz occurred_at
    }
    SECTOR {
        uuid id PK
        uuid organization_id FK
        text code
        text name
        geometry polygon
        uuid supply_reservoir_id FK
        int connections_count
        text status
    }
    RESERVOIR {
        uuid id PK
        uuid organization_id FK
        text code
        geometry point
        numeric capacity_m3
        numeric min_level_m
        numeric max_level_m
    }
    PIPE_SEGMENT {
        uuid id PK
        uuid organization_id FK
        uuid sector_id FK
        text code
        geometry linestring
        text material
        int diameter_mm
        int install_year
        numeric length_m
        text criticality
    }
    METER {
        uuid id PK
        uuid organization_id FK
        uuid sector_id FK
        text code
        geometry point
        text customer_category
        text model
        date installed_on
        text reading_frequency
        text status
    }
    SENSOR {
        uuid id PK
        uuid organization_id FK
        uuid sector_id FK
        text code
        text kind
        text role
        geometry point
        uuid pipe_segment_id FK
        uuid reservoir_id FK
        numeric valid_min
        numeric valid_max
        text unit
        text status
    }
```

Notas:

- `sensor.kind`: `pressure` | `flow` | `level`. `sensor.role`: `sector_inlet`, `sector_outlet`, `network`, `reservoir` — define o uso no balanço hídrico (macromedição).
- `meter.reading_frequency`: `hourly` (medição inteligente) ou `daily`/`monthly` (leitura convencional), para refletir redes mistas.
- Um setor pode ter múltiplas entradas/saídas; o balanço considera `inlet − outlet`.

### 3.2 Ingestão e telemetria

```mermaid
erDiagram
    INGESTION_BATCH ||--o{ INGESTION_ERROR : "gera"
    INGESTION_BATCH ||--o{ SENSOR_READING : "origina"
    INGESTION_BATCH ||--o{ METER_READING : "origina"
    SENSOR ||--o{ SENSOR_READING : "mede"
    METER ||--o{ METER_READING : "mede"
    SENSOR ||--o{ DATA_QUALITY_ISSUE : "afetado por"

    INGESTION_BATCH {
        uuid id PK
        uuid organization_id FK
        text idempotency_key UK
        text source
        text format
        text object_key
        text status
        int received_count
        int accepted_count
        int rejected_count
        int duplicate_count
        timestamptz received_at
        timestamptz processed_at
    }
    INGESTION_ERROR {
        uuid id PK
        uuid batch_id FK
        int record_index
        text code
        text message
        jsonb raw
    }
    SENSOR_READING {
        uuid organization_id
        uuid sensor_id
        timestamptz ts
        double value
        text quality
        uuid batch_id
        timestamptz ingested_at
    }
    METER_READING {
        uuid organization_id
        uuid meter_id
        timestamptz ts
        double cumulative_m3
        double consumption_m3
        text quality
        uuid batch_id
    }
    DATA_QUALITY_ISSUE {
        uuid id PK
        uuid organization_id FK
        text device_type
        uuid device_id
        text issue_type
        timestamptz starts_at
        timestamptz ends_at
        text severity
        jsonb details
        text status
    }
```

Notas:

- `sensor_reading` e `meter_reading` são **hypertables TimescaleDB**, particionadas por `ts`, chave única `(organization_id, device_id, ts)` — base da deduplicação idempotente (`ON CONFLICT DO NOTHING`/regra de atualização explícita).
- Sem `id` próprio nas leituras: a chave natural basta e economiza espaço em ~10⁸ linhas.
- Compressão nativa após 7 dias; retenção configurável.
- **Agregados contínuos** (continuous aggregates): `sector_flow_hourly`, `sector_flow_daily`, `meter_consumption_daily`, base para VMN, balanço e painéis.
- `data_quality_issue.issue_type`: `gap`, `stuck_value`, `out_of_range`, `drift`, `noise`, `duplicate_conflict`, `clock_skew`.

### 3.3 Detecção, predição e incidentes

```mermaid
erDiagram
    MODEL_VERSION ||--o{ DETECTION_RUN : "usado em"
    DETECTION_RUN ||--o{ ANOMALY : "produz"
    ANOMALY }o--|| SUSPICION : "agrupada em"
    SUSPICION }o--o| INCIDENT : "promovida a"
    INCIDENT ||--o{ INCIDENT_EVENT : "linha do tempo"
    INCIDENT ||--o{ WORK_ORDER : "gera"
    WORK_ORDER ||--o| VERIFICATION_OUTCOME : "resulta em"
    MODEL_VERSION ||--o{ RISK_SCORE : "calcula"
    MODEL_VERSION ||--o{ FORECAST : "gera"

    MODEL_VERSION {
        uuid id PK
        text name
        text version
        text kind
        text artifact_uri
        jsonb params
        jsonb metrics
        text status
        timestamptz trained_at
    }
    DETECTION_RUN {
        uuid id PK
        uuid organization_id FK
        uuid model_version_id FK
        text scope_type
        uuid scope_id
        timestamptz window_start
        timestamptz window_end
        text status
    }
    ANOMALY {
        uuid id PK
        uuid organization_id FK
        uuid detection_run_id FK
        text anomaly_type
        text entity_type
        uuid entity_id
        timestamptz starts_at
        double observed
        double expected
        double score
        jsonb evidence
    }
    SUSPICION {
        uuid id PK
        uuid organization_id FK
        text suspected_type
        text entity_type
        uuid entity_id
        geometry location
        double confidence
        double est_loss_lps
        text status
        text dismiss_reason
        uuid incident_id FK
        timestamptz first_seen_at
        timestamptz last_seen_at
    }
    INCIDENT {
        uuid id PK
        uuid organization_id FK
        text code
        text type
        text status
        int priority_score
        text priority
        jsonb priority_factors
        geometry location
        uuid sector_id FK
        timestamptz opened_at
        timestamptz resolved_at
    }
    INCIDENT_EVENT {
        uuid id PK
        uuid incident_id FK
        text event_type
        uuid actor_id
        jsonb payload
        timestamptz occurred_at
    }
    WORK_ORDER {
        uuid id PK
        uuid organization_id FK
        uuid incident_id FK
        text code
        text type
        text status
        text assigned_team
        timestamptz scheduled_for
        timestamptz started_at
        timestamptz completed_at
        numeric cost_brl
    }
    VERIFICATION_OUTCOME {
        uuid id PK
        uuid work_order_id FK
        text outcome
        uuid confirmed_asset_id
        double est_volume_lost_m3
        text notes
        uuid recorded_by
        timestamptz recorded_at
    }
    RISK_SCORE {
        uuid id PK
        uuid organization_id FK
        uuid model_version_id FK
        text entity_type
        uuid entity_id
        double score
        jsonb factors
        date as_of
    }
    FORECAST {
        uuid organization_id
        uuid model_version_id
        uuid sector_id
        timestamptz target_ts
        timestamptz issued_at
        double predicted
        double lower
        double upper
    }
```

Estados:

- `suspicion.status`: `open` → `observing` | `dismissed` | `promoted`; `open` também pode ir para `auto_resolved` quando o sinal normaliza.
- `incident.status`: `open` → `investigating` → `repair_scheduled` → `in_repair` → `resolved` → `closed`; `cancelled` a partir de estados não terminais.
- `work_order.status`: `draft` → `scheduled` → `in_progress` → `completed` | `cancelled`.
- `verification_outcome.outcome`: `leak_confirmed`, `burst_confirmed`, `sensor_fault`, `meter_fault`, `no_issue_found`, `other_cause`.

Propriedade e rastreabilidade:

- **`suspicion` pertence ao módulo `detection`.** A triagem (RF-INC-01) é uma tela e um caso de uso do módulo
  `incidents`, que altera o estado da suspeita **somente** pela interface pública de `detection`
  (`dismiss`, `observe`, `mark_promoted`). Os eventos de suspeita são sempre produzidos por `detection`.
- **`model_version` fica no schema `platform`** (registro de modelos compartilhado por `detection` e `prediction`),
  sem `organization_id` enquanto os modelos forem globais. Se surgirem modelos por organização, o campo será
  adicionado com RLS.
- Cada `anomaly`, `suspicion` e `risk_score` guarda: `model_version_id`, evidências (`evidence`/`factors`),
  janela e fontes de dados (`detection_run`), atendendo RNF-60 e o risco R15.

### 3.4 Automação e plataforma

| Entidade | Campos principais | Observações |
|----------|------------------|-------------|
| `automation.alert_rule` | `id, organization_id, name, event_type, condition (jsonb), action (jsonb), cooldown_minutes, enabled` | Condições declarativas validadas por esquema (sem execução de código arbitrário) |
| `automation.notification` | `id, organization_id, user_id, channel, title, body, link, related_entity, read_at, sent_at, status` | Canal `in_app` / `email` |
| `platform.outbox_event` | `id, organization_id, event_type, aggregate_type, aggregate_id, payload (jsonb), occurred_at, published_at, attempts` | Gravado na mesma transação da mudança de estado |
| `platform.job_queue` | Gerenciada pela biblioteca de fila escolhida ([ADR-0004](adr/0004-processamento-assincrono.md)) | — |
| `platform.model_version` | Ver diagrama 3.3 | Registro de modelos; artefatos no object storage |

## 4. Fora do banco operacional

| Dado | Onde | Motivo |
|------|------|--------|
| Arquivos brutos recebidos | Object storage (`ingestion/raw/<org>/<batch>`) | Reprocessamento e auditoria |
| Artefatos de modelos | Object storage (`models/<name>/<version>`) | Versionamento |
| **Ground truth do simulador** | Diretório/bucket do simulador (`simulation/<scenario>/ground_truth.parquet`), **fora** do schema operacional | Evitar vazamento de rótulos para a detecção ([ADR-0009](adr/0009-dados-sinteticos-ground-truth.md)) |

## 5. Estimativa de volume (12 meses)

Premissas: sensores a cada 15 min; 10% dos hidrômetros inteligentes (leitura horária); demais com leitura diária.
Cenários definidos no [PRD §7.2](02-prd-v1.md#72-cenários-de-simulação-decisão-a1-2026-12-18).

| Série | `vale-das-aguas` (principal) | `stress` |
|-------|------------------------------|----------|
| Sensores | 120 × 96 × 365 ≈ 4,2 milhões | 500 × 96 × 365 ≈ 17,5 milhões |
| Hidrômetros inteligentes | 2.000 × 24 × 365 ≈ 17,5 milhões | 10.000 × 24 × 365 ≈ 87,6 milhões |
| Hidrômetros convencionais | 18.000 × 365 ≈ 6,6 milhões | 90.000 × 365 ≈ 32,9 milhões |
| **Total** | **≈ 28 milhões** | **≈ 138 milhões** |

Com compressão do TimescaleDB, o cenário principal cabe confortavelmente numa máquina de desenvolvimento.
O cenário `stress` é usado apenas em testes de carga; o CI usa `small`. A proporção de hidrômetros
inteligentes e as frequências são parâmetros do simulador.
