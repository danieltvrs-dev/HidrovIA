# 07 — Estrutura Proposta do Repositório

Monorepo único ([ADR-0010](adr/0010-monorepo-ferramentas.md)). A estrutura abaixo é a **meta**; as pastas
são criadas somente quando a fase correspondente começar (nada de diretórios vazios sem finalidade).

```text
hidrovia/
├── README.md                     # Visão rápida, como rodar, links para /docs
├── .env.example                  # Variáveis necessárias, sem valores secretos
├── .gitignore
├── .editorconfig
├── docker-compose.yml            # db, minio, mailpit, api, worker, web
├── Makefile                      # Atalhos: make up, make test, make seed-small...
│
├── .github/
│   └── workflows/
│       ├── backend.yml           # ruff, mypy, import-linter, pytest (unit + integração)
│       ├── frontend.yml          # eslint, tsc, vitest, build
│       └── security.yml          # varredura de segredos e dependências
│
├── docs/                         # Esta documentação
│   ├── adr/                      # Architecture Decision Records
│   ├── models/                   # Cartões de modelo (model cards)
│   └── runbooks/                 # Backup/restore, operação (fases posteriores)
│
├── backend/
│   ├── pyproject.toml            # Gerenciado com uv
│   ├── alembic.ini
│   ├── migrations/               # Alembic (uma árvore; schemas por módulo)
│   ├── src/hidrovia/
│   │   ├── main.py               # App FastAPI (entrada da API)
│   │   ├── worker.py             # Entrada do worker
│   │   ├── shared/               # Infra transversal — SEM regra de negócio
│   │   │   ├── config.py         # pydantic-settings
│   │   │   ├── db.py             # engine, sessão, contexto de tenancy (RLS)
│   │   │   ├── auth.py           # verificação de JWT/API key, dependências FastAPI
│   │   │   ├── events.py         # envelope de evento, outbox, despacho
│   │   │   ├── jobs.py           # abstração da fila
│   │   │   ├── logging.py        # logs estruturados
│   │   │   ├── errors.py         # erros padronizados (RFC 9457)
│   │   │   └── units.py          # conversão para unidades canônicas
│   │   └── modules/
│   │       ├── iam/              # M10 Administration & Security
│   │       ├── infrastructure/   # M1
│   │       ├── ingestion/        # M2
│   │       ├── processing/       # M3
│   │       ├── detection/        # M4
│   │       ├── prediction/       # M5
│   │       ├── geospatial/       # M6
│   │       ├── incidents/        # M7
│   │       ├── automation/       # M8
│   │       └── analytics/        # M9
│   │           # cada módulo:
│   │           #   api/ application/ domain/ infrastructure/ public.py
│   └── tests/
│       ├── unit/                 # espelha modules/
│       ├── integration/          # PostgreSQL real via testcontainers
│       └── contract/             # contratos de ingestão e eventos (JSON Schema)
│
├── frontend/
│   ├── package.json              # pnpm
│   ├── vite.config.ts
│   ├── src/
│   │   ├── app/                  # rotas, providers, layout
│   │   ├── features/             # por domínio: map, suspicions, incidents, work-orders,
│   │   │                         #   analytics, data-quality, infrastructure, admin
│   │   ├── components/ui/        # componentes base (shadcn/ui) com tema HidrovIA
│   │   ├── lib/api/              # cliente gerado do OpenAPI + TanStack Query
│   │   ├── lib/                  # utilitários (formatação, unidades, datas)
│   │   └── styles/               # tokens de design (cores, tipografia)
│   └── tests/
│
├── simulator/
│   ├── pyproject.toml            # pacote independente: hidrovia-simulator
│   ├── scenarios/                # small.yaml, full.yaml, evaluation.yaml
│   ├── src/hidrovia_sim/
│   │   ├── network.py            # geração da infraestrutura georreferenciada
│   │   ├── demand.py             # padrões de consumo
│   │   ├── hydraulics.py         # vazão/pressão/nível (estatístico)
│   │   ├── events.py             # injeção de vazamentos, rupturas, falhas
│   │   ├── work_orders.py        # histórico de OS
│   │   ├── writers.py            # saída em arquivos (Parquet/CSV/GeoJSON)
│   │   └── client.py             # envio via contratos de ingestão (modo live)
│   └── tests/
│
├── ml/
│   ├── pyproject.toml            # depende de backend (features compartilhadas) + xgboost
│   ├── pipelines/                # treino/avaliação reproduzíveis (CLI)
│   ├── evaluation/               # avaliação contra ground truth do simulador
│   └── notebooks/                # exploração; nunca usados em produção
│
├── contracts/
│   ├── ingestion/                # JSON Schemas de payloads de ingestão
│   └── events/                   # JSON Schemas de eventos de domínio
│
└── infra/
    ├── docker/                   # Dockerfiles (api/worker, web)
    ├── db/init/                  # extensões (postgis, timescaledb), roles, RLS base
    └── observability/            # Prometheus/Grafana (fase posterior)
```

## Repositório remoto

*(Decisão Q5, 2026-12-18)*

| Item | Situação |
|------|----------|
| Hospedagem | GitHub, repositório **público** `HidrovIA` |
| README | Criado na inicialização do repositório; será substituído pelo README do projeto na F1 |
| `.gitignore` | Template **Python** do GitHub; na F1 será complementado com entradas de Node/frontend (`node_modules/`, `dist/`), Docker e dados gerados pelo simulador |
| Licença | **Não definida** (questão A3). Enquanto não houver licença, o código é público para leitura, com todos os direitos reservados |
| Pasta local | `C:\projetos\HidrovIA` ainda não é um repositório Git; será conectada ao remoto no início da F1, preservando README e `.gitignore` existentes |

Por ser público, o repositório exige: nenhum segredo versionado (somente `.env.example`), varredura de
segredos no CI desde o primeiro *push* e dados sintéticos de grande volume fora do Git (gerados localmente pelo simulador).

## Convenções

| Tema | Convenção |
|------|-----------|
| Branches | `main` protegida; trabalho em `feat/…`, `fix/…`, `docs/…`; PR obrigatório |
| Commits | Conventional Commits (`feat(ingestion): …`) |
| Versionamento | SemVer para o produto; versões de modelos independentes (`leak-mnf@1.2.0`) |
| Contratos | `contracts/` é a fonte da verdade; testes de contrato validam backend e simulador contra ela |
| Configuração | 12-factor: tudo por variável de ambiente; `.env.example` documenta cada uma |
| Python | `uv`, Ruff (lint+format), mypy, pytest, import-linter |
| Frontend | `pnpm`, ESLint, Prettier, Vitest; Playwright em fase posterior |

## Por que `simulator/` e `ml/` são pacotes separados

- **Simulador** representa um sistema externo. Mantê-lo fora do `backend` impede que ele use atalhos internos e garante que fale apenas pelos contratos.
- **ML** tem dependências pesadas de treino e ciclo próprio. A **inferência** roda no worker do backend; o código de *features* fica no backend (`modules/detection`, `modules/prediction`) e é importado pelos pipelines de treino, garantindo que treino e inferência usem a mesma transformação.
