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
│   ├── scenarios/                # small.yaml, vale-das-aguas.yaml, stress.yaml, evaluation.yaml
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
| Hospedagem | GitHub, repositório **público** `danieltvrs-dev/HidrovIA` |
| README | Reescrito com a identidade do produto (PR #1, 2026-12-18) |
| `.gitignore` | Template **Python** do GitHub, complementado com regras de segredos, Node, dados gerados, artefatos de ML e volumes Docker (PR #1) |
| Licença | **Sem licença definida** (decisão A3). Não há arquivo `LICENSE`. Todos os direitos são reservados até decisão futura: o código pode ser lido no GitHub, mas não pode ser copiado, modificado ou redistribuído sem autorização |
| Pasta local | Conectada ao remoto em 2026-12-18; commits com o e-mail privado do GitHub |

Por ser público, o repositório exige: nenhum segredo versionado (somente `.env.example`), varredura de
segredos no CI desde o primeiro *push* e dados sintéticos de grande volume fora do Git (gerados localmente pelo simulador).

> **Licença (A3):** a escolha de uma licença (ex.: permissiva, copyleft ou proprietária) será registrada em ADR
> próprio quando o responsável pelo produto decidir. Enquanto isso, contribuições externas não são aceitas.

## Proteção da branch `main`

### Estado verificado em 2026-12-18

| Item | Estado |
|------|--------|
| Branch protection clássica | Não configurada |
| Rulesets | Nenhum |
| Secret scanning / push protection | Ativos |
| Alertas e atualizações do Dependabot | Desativados |
| Apagar branches após merge | Desativado |
| Métodos de merge | Merge commit, squash e rebase permitidos |

Nenhuma proteção está ativa: hoje é possível enviar diretamente para a `main`, forçar *push* e apagá-la.

### Ruleset recomendado

Em **Settings → Rules → Rulesets → New branch ruleset**:

| Configuração | Valor recomendado | Motivo |
|--------------|-------------------|--------|
| Nome | `main-protection` | — |
| Enforcement status | **Active** | — |
| Bypass list | **Vazia** | Nem o administrador contorna as regras; mudanças emergenciais também passam por PR |
| Target branches | **Include default branch** | Aplica à `main` |
| Restrict deletions | **Ativado** | Impede apagar a `main` |
| Block force pushes | **Ativado** | Preserva o histórico |
| Require a pull request before merging | **Ativado** | Nada entra na `main` sem PR |
| ↳ Required approvals | **0** enquanto houver um único desenvolvedor; **1** quando houver outro revisor | O GitHub não permite aprovar o próprio PR; com 1 aprovação obrigatória, nenhum PR poderia ser integrado |
| ↳ Dismiss stale approvals on new commits | Ativado | Relevante quando houver revisores |
| ↳ Require conversation resolution | **Ativado** | Comentários de revisão precisam ser resolvidos |
| ↳ Allowed merge methods | Merge e squash | Preserva commits pequenos (merge) ou consolida PRs simples (squash) |
| Require status checks to pass | **Ativar somente na F1**, quando existir o job `ci-gate` ([ADR-0010](adr/0010-monorepo-ferramentas.md)) | Exigir uma verificação que ainda não existe bloquearia todo merge |
| ↳ Require branches to be up to date | Ativado (junto com as verificações) | Testa o código como ficará na `main` |
| Require linear history | Desativado | Incompatível com merge commits |
| Require signed commits | Desativado por enquanto | Pode ser adotado depois, com configuração de assinatura local |

Outras configurações do repositório:

| Configuração | Onde | Valor |
|--------------|------|-------|
| Automatically delete head branches | Settings → General → Pull Requests | Ativado |
| Dependabot alerts e security updates | Settings → Code security | Ativados |
| Private vulnerability reporting | Settings → Code security | Ativado (repositório público) |
| Keep my email addresses private / Block command line pushes that expose my email | Configurações da conta → Emails | Ativados |

Essas configurações são feitas pelo responsável pelo repositório no GitHub. Depois de aplicadas, o estado
desta seção deve ser verificado novamente e atualizado.

## Convenções

| Tema | Convenção |
|------|-----------|
| Branches | `main` estável e protegida por ruleset; trabalho em `feature/…`, `fix/…`, `docs/…`, `refactor/…`; integração somente por PR após revisão e CI |
| Commits | Conventional Commits (`feat`, `fix`, `docs`, `refactor`, `test`, `chore`, `perf`); pequenos e de propósito único; sem trailers de ferramentas; feitos somente com autorização do responsável |
| Versionamento | SemVer para o produto; versões de modelos independentes (`leak-mnf@1.2.0`) |
| Contratos | `contracts/` é a fonte da verdade; testes de contrato validam backend e simulador contra ela |
| Configuração | 12-factor: tudo por variável de ambiente; `.env.example` documenta cada uma |
| Python | `uv`, Ruff (lint+format), mypy, pytest, import-linter |
| Frontend | `pnpm`, ESLint, Prettier, Vitest; Playwright em fase posterior |

## Por que `simulator/` e `ml/` são pacotes separados

- **Simulador** representa um sistema externo. Mantê-lo fora do `backend` impede que ele use atalhos internos e garante que fale apenas pelos contratos.
- **ML** tem dependências pesadas de treino e ciclo próprio. A **inferência** roda no worker do backend; o código de *features* fica no backend (`modules/detection`, `modules/prediction`) e é importado pelos pipelines de treino, garantindo que treino e inferência usem a mesma transformação.
