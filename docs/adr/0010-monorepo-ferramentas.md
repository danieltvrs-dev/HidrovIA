# ADR-0010 — Monorepo e ferramentas de desenvolvimento

- **Status:** Proposto
- **Data:** 2026-12-18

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
