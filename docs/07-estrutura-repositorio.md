# 07 — Estrutura Proposta do Repositório

Monorepo único ([ADR-0010](adr/0010-monorepo-ferramentas.md)). A estrutura abaixo é a **meta**; as pastas
são criadas somente quando a fase correspondente começar (nada de diretórios vazios sem finalidade).

```text
hidrovia/
├── README.md                     # Visão rápida, como rodar, links para /docs
├── .env.example                  # Variáveis necessárias, sem valores secretos
├── .gitignore
├── .gitattributes                # Fins de linha LF (E1)
├── .editorconfig                 # Convenções de edição (E1)
├── .python-version               # Versão do Python (E1)
├── docker-compose.yml            # db, minio, mailpit, api, worker, web
├── Makefile                      # Atalhos: make up, make test, make seed-small...
│
├── .github/
│   ├── dependabot.yml            # Atualizações de dependências (E1; novos ecossistemas na E4 e E9)
│   └── workflows/
│       ├── backend.yml           # ruff, mypy, import-linter, pytest (unit + integração)
│       ├── frontend.yml          # eslint, tsc, vitest, build
│       └── security.yml          # varredura de segredos e dependências
│
├── docs/                         # Esta documentação
│   ├── adr/                      # Architecture Decision Records
│   ├── models/                   # Cartões de modelo (model cards)
│   └── runbooks/                 # Ambiente local e versões fixadas (E1); backup/restore e operação depois
│
├── backend/
│   ├── pyproject.toml            # Gerenciado com uv
│   ├── uv.lock                   # Versionado (E1)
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

### Estado verificado em 2026-12-18 (após a configuração)

Configurações G1, G3 e G4 aplicadas e verificadas pela API do GitHub em 2026-12-18; G5 configurada pelo
responsável na conta do GitHub.

| Item | Pendência | Estado | Evidência |
|------|-----------|--------|-----------|
| Ruleset `main-protection` | G1 | ✅ Ativo (`enforcement: active`), ID `29905765`, alvo: branch padrão (`main`) | `GET /repos/danieltvrs-dev/HidrovIA/rules/branches/main` lista as três regras do ruleset; página: https://github.com/danieltvrs-dev/HidrovIA/rules/29905765 |
| ↳ Pull Request obrigatório | G1 | ✅ Ativo | Regra `pull_request` |
| ↳ Aprovações obrigatórias | G1 | ✅ 0 (projeto mantido individualmente) | `required_approving_review_count: 0` |
| ↳ Aprovações antigas descartadas após novo *push* | G1 | ✅ Ativo | `dismiss_stale_reviews_on_push: true` |
| ↳ Conversas de revisão resolvidas | G1 | ✅ Obrigatório | `required_review_thread_resolution: true` |
| ↳ Métodos de merge | G1 | ✅ Merge e squash | `allowed_merge_methods: ["merge", "squash"]` |
| ↳ *Force push* | G1 | ✅ Bloqueado | Regra `non_fast_forward` |
| ↳ Exclusão da `main` | G1 | ✅ Bloqueada | Regra `deletion` |
| ↳ Lista de exceções (*bypass*) | G1 | ✅ Vazia | `bypass_actors: []` |
| Branch protection clássica | — | Não usada (substituída pelo ruleset) | `GET …/branches/main/protection` → 404 |
| Verificação obrigatória `ci-gate` | G2 | ⏳ **Pendente — depende da E4** | Não configurada de propósito: exigir uma verificação inexistente bloquearia todo merge |
| Dependabot alerts | G3 | ✅ Ativo | `GET …/vulnerability-alerts` → 204 |
| Dependabot security updates | G3 | ✅ Ativo e não pausado | `GET …/automated-security-fixes` → `{"enabled": true, "paused": false}` |
| Arquivo `.github/dependabot.yml` | G3 | Não criado (intencional) | Não há arquivos de dependências na `main` |
| *Private vulnerability reporting* | G4 | ✅ Ativo | `GET …/private-vulnerability-reporting` → `{"enabled": true}` |
| Exclusão automática de branches após merge | G4 | ✅ Ativa | `delete_branch_on_merge: true` |
| *Secret scanning* | G4 | ✅ Ativo (já estava) | `security_and_analysis.secret_scanning: enabled` |
| *Push protection* | G4 | ✅ Ativo (já estava) | `security_and_analysis.secret_scanning_push_protection: enabled` |
| *Code scanning* (CodeQL) | G4 | Não configurado (intencional) | `code-scanning/default-setup` → `not-configured`; não há código para analisar |
| Detecção de padrões genéricos de segredos e verificação de validade | — | Desativados | Podem depender de licença paga; não ativados sem decisão prévia |
| Privacidade de e-mail (*Keep my email addresses private*) | G5 | ✅ Configurada pelo responsável | Informado pelo responsável; commits usam o endereço *noreply* do GitHub (`225047174+danieltvrs-dev@users.noreply.github.com`). Configuração da conta não verificável pela API com as permissões atuais |

**Efeito prático:** nenhuma alteração entra na `main` sem Pull Request; a `main` não pode ser apagada nem
reescrita por *force push*. O responsável continua podendo editar ou desativar o ruleset como administrador
do repositório, mas, com a lista de exceções vazia, também integra alterações somente por PR.

### Pontos de atenção

| # | Ponto | Situação |
|---|-------|----------|
| 1 | O GitHub incluiu automaticamente no ruleset o parâmetro `require_extra_approval_for_unattributed_changes: true` | **Mantido inalterado.** O comportamento ainda **não foi testado na prática**. Pelo nome, pode exigir aprovação adicional para commits não associados a uma conta do GitHub; como o responsável não pode aprovar o próprio PR, isso poderia impedir o merge nesse caso. Os commits do projeto usam o endereço *noreply* associado à conta, então nenhum impacto é esperado. Se um merge for bloqueado sem motivo aparente, este é o primeiro item a revisar |
| 2 | Bloqueio de *push* direto na `main` | Comprovado pela configuração verificada na API; não foi feito teste prático, pois exigiria commit e *push* fora de um PR |
| 3 | Dependabot habilitado sem arquivos de dependências | Só passa a monitorar dependências quando os arquivos correspondentes existirem |

### Configurações que dependem de entregas futuras

| Configuração | Entrega | Observação |
|--------------|---------|------------|
| Exigir `ci-gate` no ruleset (G2), com *branches* atualizadas | E4 | Somente depois que o job existir e os cenários de teste da E4 passarem |
| `.github/dependabot.yml` — ecossistema Python/uv | E1 | Junto com o `uv.lock` |
| `.github/dependabot.yml` — GitHub Actions | E4 | Junto com os workflows |
| `.github/dependabot.yml` — npm/pnpm | E9 | Somente se o frontend for aprovado (ADR-0007) |
| *Code scanning* (CodeQL) | E3 ou E4 | Reavaliar quando houver código Python no repositório |

### Histórico de verificações

| Data | Estado |
|------|--------|
| 2026-12-18 (antes da configuração) | Sem branch protection clássica e sem rulesets; *secret scanning* e *push protection* ativos; alertas e atualizações do Dependabot desativados; exclusão de branches após merge desativada; merge commit, squash e rebase permitidos. Era possível enviar diretamente para a `main`, forçar *push* e apagá-la |
| 2026-12-18 (após a configuração) | G1, G3, G4 e G5 concluídas, conforme a tabela acima; G2 pendente até a E4 |

### Ruleset recomendado (referência)

Configuração recomendada que serviu de base para o ruleset aplicado. Em **Settings → Rules → Rulesets → New branch ruleset**:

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

Todas as configurações desta tabela foram aplicadas em 2026-12-18 (ver "Estado verificado"). Qualquer mudança
futura nas regras deve ser verificada pela API e registrada no histórico de verificações.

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
