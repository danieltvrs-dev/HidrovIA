# 05 — Arquitetura C4: Contexto e Containers

Modelo [C4](https://c4model.com/). Níveis 1 (Contexto) e 2 (Containers). O nível 3 (Componentes)
será detalhado por módulo durante a implementação.

## 1. Nível 1 — Contexto do sistema

```mermaid
flowchart TB
    subgraph Pessoas
        OP["👤 Operador(a) do CCO<br/><i>monitora e faz triagem</i>"]
        AN["👤 Analista de Perdas<br/><i>investiga setores</i>"]
        SUP["👤 Supervisor(a) de Campo<br/><i>gerencia OS</i>"]
        GES["👤 Gestor(a)<br/><i>acompanha indicadores</i>"]
        ADM["👤 Admin da Organização<br/><i>usuários e integrações</i>"]
    end

    HV["<b>HidrovIA</b><br/>Plataforma de monitoramento,<br/>detecção e gestão de perdas"]

    subgraph Externos["Sistemas externos"]
        SIM["Simulador TAVS Water<br/>Distribution Network<br/><i>(Vale das Águas — fictício)</i>"]
        IOT["Sensores IoT / SCADA<br/><i>(futuro)</i>"]
        AMI["Sistemas de leitura de<br/>hidrômetros / comercial<br/><i>(futuro)</i>"]
        SMTP["Servidor de e-mail"]
        EXT["Sistemas externos via<br/>webhook <i>(futuro)</i>"]
        MAPS["Mapa-base cartográfico<br/>público <i>(tiles)</i>"]
    end

    OP -->|HTTPS, navegador| HV
    AN -->|HTTPS, navegador| HV
    SUP -->|HTTPS, navegador| HV
    GES -->|HTTPS, navegador| HV
    ADM -->|HTTPS, navegador| HV
    SIM -->|leituras e cadastro<br/>API REST e arquivos| HV
    IOT -.->|leituras| HV
    AMI -.->|leituras de consumo| HV
    HV -->|notificações| SMTP
    HV -.->|eventos| EXT
    HV -->|estilo e tiles base| MAPS
```

**Fronteiras importantes**

- O HidrovIA **lê** dados de sistemas operacionais; não comanda equipamentos.
- O simulador é tratado **como sistema externo**: usa os mesmos contratos que uma fonte real.
- O *ground truth* do simulador não entra no HidrovIA pelo fluxo operacional; é lido apenas pelo módulo de avaliação, em ambiente de desenvolvimento.

## 2. Nível 2 — Containers

```mermaid
flowchart TB
    USR["👤 Usuários<br/>(navegador)"]
    SRC["Fontes de dados<br/>(simulador, futuras integrações)"]

    subgraph HV["HidrovIA"]
        WEB["<b>Web App</b><br/>React + TypeScript + Vite<br/>Tailwind, shadcn/ui,<br/>MapLibre GL, ECharts<br/><i>SPA servida como estático</i>"]
        API["<b>API</b><br/>Python + FastAPI<br/><i>monólito modular:<br/>10 módulos de domínio</i><br/>REST/JSON, OpenAPI,<br/>vector tiles (MVT)"]
        WRK["<b>Worker</b><br/>Python (mesmo código da API)<br/><i>processamento assíncrono,<br/>detecção, agendamentos,<br/>publicação do outbox</i>"]
        DB[("<b>Banco de dados</b><br/>PostgreSQL + PostGIS<br/>+ TimescaleDB<br/><i>dados operacionais,<br/>geográficos, séries temporais,<br/>fila de jobs, outbox</i>")]
        OBJ[("<b>Object Storage</b><br/>S3-compatível (MinIO em dev)<br/><i>arquivos enviados,<br/>artefatos de modelos,<br/>relatórios</i>")]
    end

    ML["<b>ML Training</b><br/>Python, scikit-learn, XGBoost<br/><i>treino e avaliação offline</i>"]
    SMTP["Servidor SMTP<br/>(Mailpit em dev)"]

    USR -->|HTTPS| WEB
    WEB -->|JSON/HTTPS + JWT| API
    SRC -->|JSON/HTTPS + API key<br/>upload de arquivos| API
    API -->|SQL| DB
    API -->|arquivos| OBJ
    API -->|enfileira jobs<br/>na mesma transação| DB
    WRK -->|consome jobs, grava resultados| DB
    WRK -->|lê arquivos / modelos| OBJ
    WRK -->|e-mail| SMTP
    ML -->|lê dados históricos| DB
    ML -->|publica artefato + métricas| OBJ
    ML -->|registra versão do modelo| DB
```

### Responsabilidades dos containers

| Container | Tecnologia | Responsabilidade | Escala |
|-----------|-----------|------------------|--------|
| **Web App** | React, TS, Vite, Tailwind, shadcn/ui, MapLibre GL JS, ECharts, TanStack Query | Interface; nenhuma regra de negócio crítica | Estático (CDN/Nginx) |
| **API** | FastAPI, Pydantic v2, SQLAlchemy 2, GeoAlchemy2, Uvicorn | Endpoints REST, autenticação, autorização, validação, gravação transacional, enfileiramento | Horizontal, sem estado |
| **Worker** | Mesmo pacote Python; fila em PostgreSQL | Processamento de lotes, validação/qualidade, agregações, detecção, notificações, publicação de eventos do outbox, jobs agendados | Horizontal (N workers) |
| **Banco** | PostgreSQL + PostGIS + TimescaleDB | Fonte da verdade; RLS por organização; hypertables para telemetria | Vertical inicialmente; réplicas de leitura depois |
| **Object Storage** | S3 / MinIO | Arquivos brutos de ingestão (retidos para reprocessamento), artefatos de modelos, relatórios | Gerenciado |
| **ML Training** | Python, pandas, scikit-learn, XGBoost | Pipelines de treino e avaliação, executados sob demanda (CLI) | Offline |

> A API e o Worker são **o mesmo código-fonte** (mesmo pacote `hidrovia`), executados com
> pontos de entrada diferentes. Isso mantém o monólito modular com um único modelo de domínio.

## 3. Estrutura interna do monólito modular

Cada módulo segue camadas internas, e só expõe uma **interface pública** aos demais.

```mermaid
flowchart LR
    subgraph MOD["módulo (ex.: incidents)"]
        direction TB
        APIL["api/<br/>rotas FastAPI, schemas"] --> APP["application/<br/>casos de uso, serviços"]
        APP --> DOM["domain/<br/>entidades, regras, eventos<br/><i>sem dependência de framework</i>"]
        APP --> INF["infrastructure/<br/>repositórios SQLAlchemy,<br/>adaptadores"]
        INF --> DOM
        PUB["public.py<br/>interface para outros módulos"] --> APP
    end
```

Regras de dependência (verificadas por `import-linter` no CI):

1. Um módulo só importa de outro módulo via `public.py` dele ou reagindo a seus **eventos**.
2. `domain/` não importa FastAPI, SQLAlchemy nem outros módulos.
3. Módulos não leem tabelas de outros módulos diretamente. Exceção controlada: `analytics` e `geospatial` podem ler *views* de leitura publicadas pelo módulo dono no próprio schema (ex.: `infra.v_assets_geo`). A *view* é parte do contrato público do módulo.
4. Recursos compartilhados (`shared/`): configuração, banco, autenticação, tenancy, eventos, logging — sem regra de negócio.

## 4. Fluxos principais

### 4.1 Ingestão → detecção

```mermaid
sequenceDiagram
    autonumber
    participant S as Fonte (simulador)
    participant A as API (ingestion)
    participant DB as PostgreSQL
    participant W as Worker
    S->>A: POST /ingestion/readings (Idempotency-Key, API key)
    A->>A: valida esquema e autenticação
    A->>DB: grava ingestion_batch + leituras brutas + job (mesma transação)
    A-->>S: 202 Accepted {batch_id}
    W->>DB: obtém job "process_batch"
    W->>DB: valida, normaliza, deduplica, grava leituras + data_quality_issues
    W->>DB: outbox: telemetry.batch.processed
    W->>DB: job agendado "detect_sector" (por setor/janela)
    W->>DB: grava detections e cria ou atualiza suspicion
    W->>DB: outbox: detection.suspicion.raised
    W->>DB: automation avalia regras → notifications
```

### 4.2 Triagem → resultado

```mermaid
sequenceDiagram
    autonumber
    actor O as Operadora
    actor SP as Supervisor
    participant A as API
    participant DB as PostgreSQL
    O->>A: POST /suspicions/{id}/promote
    A->>DB: cria incident, vincula suspeita, audit_log, outbox incident.created
    SP->>A: POST /incidents/{id}/work-orders
    A->>DB: cria work_order, outbox work_order.created
    SP->>A: POST /work-orders/{id}/complete {outcome: leak_confirmed, ...}
    A->>DB: atualiza OS, grava verification_outcome (rótulo), outbox
    Note over DB: rótulo disponível para avaliação e re-treino
```

## 5. Ambientes

| Ambiente | Composição | Dados |
|----------|-----------|-------|
| Local (dev) | Docker Compose: db, api, worker, web (Vite dev server); minio entra na F3 e mailpit quando houver e-mail (F7) | Cenário `small`; cenário principal `vale-das-aguas` sob demanda |
| CI | GitHub Actions + containers efêmeros (PostgreSQL com extensões) | Fixtures + cenário `small` |
| Testes de carga | Execução local dedicada | Cenário `stress` (até 100 mil hidrômetros) |
| Demo hospedada | **Avaliada somente após a conclusão do MVP** (decisão Q6); até lá, a demonstração roda localmente | Cenário do Vale das Águas |
| Produção (futuro) | Containers gerenciados, PostgreSQL gerenciado com TimescaleDB/PostGIS, S3 | Dados reais — fora do escopo atual |

## 6. Pontos de evolução previstos

| Gatilho | Evolução | Impacto no desenho atual |
|---------|----------|--------------------------|
| Ingestão contínua de alta frequência, múltiplos consumidores | Kafka entre ingestão e processamento | O *outbox* passa a publicar no Kafka; envelopes de evento já são compatíveis |
| Pipelines com dependências complexas | Airflow para orquestração | Jobs atuais viram tarefas; lógica fica nos módulos |
| Camada analítica separada | dbt + schema/warehouse analítico | `analytics` passa a ler de modelos dbt |
| Gargalo de um módulo específico | Extrair módulo como serviço | Viável porque módulos comunicam por interface pública e eventos |
