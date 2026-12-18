# Versões fixadas

> Registro das versões fixadas do HidrovIA ([ADR-0010](../adr/0010-monorepo-ferramentas.md), regra 5).
> Criado na E1 (2026-12-18). Cada entrega que fixa uma nova versão atualiza esta página no mesmo PR.

**Critério de escolha (ADR-0010, regra 5):** cada versão precisa ser suportada por todas as bibliotecas
principais que dependem dela e, no caso do banco, pela imagem com as extensões usadas.

## Onde cada versão fica fixada

| Item | Onde fica fixado | Entrega | Situação |
|------|------------------|---------|----------|
| Python | `.python-version` (raiz) e `requires-python` em `backend/pyproject.toml` | E1 | ✅ Fixado |
| uv | `required-version` em `backend/pyproject.toml` | E1 | ✅ Fixado |
| Dependências Python | `backend/uv.lock` (versionado); ferramentas diretas com `==` no `pyproject.toml` | E1 | ✅ Fixado |
| Imagem do banco | Tag de versão **e** digest (`@sha256:…`) no Compose e no CI | E2 | ⏳ Na E2 |
| Ações do GitHub | Fixadas por SHA de commit, não por tag | E4 | ⏳ Na E4 |
| Node e pnpm | `.nvmrc`/`engines` e `packageManager` no `package.json` | E9 | ⏳ Na E9 (se o ADR-0007 for aprovado) |
| Dependências JS | `pnpm-lock.yaml` (versionado) | E9 | ⏳ Na E9 (se o ADR-0007 for aprovado) |

## Versões atuais

### Python e uv

| Item | Versão | Justificativa |
|------|--------|---------------|
| Python | **3.13** (série; qualquer *patch* 3.13.x) | Série estável desde outubro de 2024, com correções de segurança até outubro de 2029. A compatibilidade com as dependências de aplicação (FastAPI, SQLAlchemy, driver PostgreSQL, Argon2, biblioteca de fila) é **reconfirmada na E3**, quando elas entram no lock. A série é fixada, e não o *patch*, para receber correções de segurança sem alterar o repositório |
| uv | **0.14.0** (exata: `required-version = "==0.14.0"`) | Versão usada para gerar e validar o `uv.lock`. Fixada com versão exata: outra versão do uv recusa o projeto, o que evita regravar o lock com outro formato ou outra resolução. Atualizar o uv é uma mudança controlada (PR próprio, lock regenerado e verificações) |

### Ferramentas de desenvolvimento do backend

Versões diretas fixadas com `==` em `backend/pyproject.toml` (grupo `dev`):

| Ferramenta | Versão | Uso |
|------------|--------|-----|
| Ruff | 0.17.8 | Lint e formatação |
| mypy | 2.5.0 | Verificação de tipos (modo estrito) |
| pytest | 9.2.0 | Testes |
| import-linter | 2.18 | Fronteiras entre módulos (ADR-0001); contratos configurados na E3 |

Versões fixadas com `==` porque mudanças de versão alteram o resultado do lint e da formatação; cada
atualização passa por um PR próprio. As dependências transitivas ficam fixadas apenas no `uv.lock`
(20 pacotes resolvidos em 2026-12-18).

## Histórico

| Data | Entrega | Mudança |
|------|---------|---------|
| 2026-12-18 | E1 | Python 3.13, uv 0.14, Ruff 0.17.8, mypy 2.5.0, pytest 9.2.0, import-linter 2.18 |
| 2026-12-18 | E1 (revisão) | uv fixado com versão exata `==0.14.0` (antes: faixa `>=0.14.0,<0.15.0`) |
