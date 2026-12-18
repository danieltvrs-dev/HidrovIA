# ADR-0010 — Monorepo e ferramentas de desenvolvimento

- **Status:** Aceito com ajustes
- **Data:** 2026-12-18
- **Histórico:** 2026-12-18 proposto → 2026-12-18 revisão técnica (recomendação: aceitar com ajustes) → 2026-12-18 **aceito com ajustes** pelo responsável pelo produto

## Contexto

Backend, frontend, simulador, ML e contratos evoluem juntos; mudanças de contrato afetam vários pacotes ao mesmo tempo.

## Decisão

**Monorepo** com pacotes `backend/`, `frontend/`, `simulator/`, `ml/`, `contracts/`, `infra/`, `docs/`.

| Área | Ferramenta | Motivo |
|------|-----------|--------|
| Python | **uv** | Resolução rápida, lockfile, gestão de versões do Python |
| Lint/format Python | **Ruff** | Substitui flake8/isort/black com uma ferramenta |
| Tipos Python | **mypy** (estrito no domínio) | Requisito de código tipado |
| Fronteiras | **import-linter** | Garante o monólito modular |
| Testes Python | **pytest** + **testcontainers** | Integração com PostgreSQL real (extensões incluídas) |
| Migrações | **Alembic** | Definido no prompt |
| JS | **pnpm** | Rápido, lockfile estrito |
| Ambiente local | **Docker Compose** | Um comando sobe tudo |
| CI | **GitHub Actions** com filtros por caminho | Só roda o que mudou |
| Segurança no CI | Varredura de segredos (gitleaks) e de dependências (pip-audit, `pnpm audit`) | RNF-05, RNF-08 |

Versões exatas (Python, PostgreSQL, extensões, Node) são fixadas na Fase 1, após verificar compatibilidade
entre PostgreSQL, PostGIS e TimescaleDB e o suporte das bibliotecas à versão do Python.

## Consequências

- Uma única PR pode alterar contrato, backend, simulador e frontend de forma atômica.
- CI precisa de filtros por caminho para não ficar lento.

## Revisão técnica (2026-12-18)

**Decisão recomendada:** aceitar com ajustes — monorepo com as ferramentas listadas.

**Justificativa:** contratos, backend, simulador e frontend mudam juntos; um monorepo permite mudanças
atômicas, revisadas em um único PR. As ferramentas escolhidas são consolidadas, rápidas e cobrem os
requisitos de tipagem, lint, testes e segurança.

**Alternativas:**

| Alternativa | Avaliação |
|-------------|-----------|
| Vários repositórios (backend, frontend, simulador) | Rejeitado: mudanças de contrato exigiriam PRs coordenados em vários repositórios |
| Poetry ou pip-tools em vez de uv | Viáveis; uv é mais rápido e também gerencia versões do Python |
| npm ou yarn em vez de pnpm | Viáveis; pnpm tem lockfile estrito e economiza espaço |

**Consequências:** um único lugar para CI e documentação; o CI precisa de filtros por caminho.

**Pontos frágeis encontrados e ajustes propostos:**

| # | Ponto | Ajuste |
|---|-------|--------|
| 1 | Verificações obrigatórias com filtros por caminho: um workflow que não roda fica "pendente" e bloqueia o merge | Um job agregador sempre executado (ex.: `ci-gate`) que é a única verificação obrigatória no ruleset |
| 2 | Fins de linha: o Git no Windows converteu LF para CRLF nos commits da Fase 0 | Adicionar `.gitattributes` (`* text=auto eol=lf`) e `.editorconfig` na F1 |
| 3 | O GitHub já tem *secret scanning* e *push protection* ativos | Manter `gitleaks` no CI como camada complementar (roda em PRs e antes do push, independente de configuração do GitHub) |
| 4 | Dependabot desativado | Ativar alertas e atualizações de segurança do Dependabot |
| 5 | Versões não fixadas | Fixar na F1 (Python, Node, PostgreSQL e extensões) com o critério: suportadas por todas as bibliotecas principais e pela imagem do banco |
| 6 | Hooks locais | `pre-commit` opcional (Ruff, gitleaks); o CI continua sendo a barreira obrigatória |
| 7 | Convenção de branches divergente das regras do projeto (`feat/…`) | Usar `feature/…`, `fix/…`, `docs/…`, `refactor/…` (corrigido em [07](../07-estrutura-repositorio.md#convenções)) |

## Aceitação (2026-12-18)

Decisão aceita pelo responsável pelo produto, com os ajustes 1–7 da revisão técnica incorporados como
**regras obrigatórias**:

1. Job agregador `ci-gate`, sempre executado, como única verificação obrigatória no ruleset da `main`.
2. `.gitattributes` (`* text=auto eol=lf`) e `.editorconfig` criados na F1.
3. `gitleaks` no CI, complementar ao *secret scanning* e à *push protection* do GitHub.
4. Alertas e atualizações de segurança do Dependabot ativados.
5. Versões de Python, Node, PostgreSQL e extensões fixadas na F1, suportadas por todas as bibliotecas principais e pela imagem do banco.
6. `pre-commit` opcional; o CI é a barreira obrigatória.
7. Branches `feature/…`, `fix/…`, `docs/…`, `refactor/…`; integração na `main` somente por PR após revisão e CI.
