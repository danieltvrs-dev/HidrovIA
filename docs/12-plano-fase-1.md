# 12 — Plano Detalhado da Fase 1: Esqueleto do Repositório e Plataforma

| Campo | Valor |
|-------|-------|
| Versão | 1.0 |
| Data | 2026-12-18 |
| Status | **Proposto — aguardando aprovação do responsável pelo produto** |
| Base | ADR-0001, 0002, 0003, 0004, 0005, 0006 e 0010 (aceitos); ADR-0007 pendente (afeta apenas a F1-B) |

> Nenhuma entrega deste plano começa antes da aprovação do plano e dos itens do
> [checklist de liberação](10-riscos-dependencias.md#52-liberação-da-fase-1).

## 1. Objetivo

Ter uma plataforma mínima, segura e testada sobre a qual os módulos de negócio serão construídos:
repositório organizado, banco com extensões validadas, backend com autenticação, autorização e isolamento
por organização, processamento assíncrono confiável, CI obrigatório e, se o ADR-0007 for aprovado, o
esqueleto do frontend.

**Fora do escopo da F1:** cadastro de infraestrutura, simulador, ingestão, detecção, mapas e qualquer
funcionalidade de negócio (F2 em diante). MinIO entra na F3 e Mailpit na F7.

## 2. Organização em entregas

A F1 é dividida em duas trilhas:

- **F1-A — Plataforma e backend** (E1–E8): depende apenas de ADRs já aceitos.
- **F1-B — Frontend** (E9): depende da aprovação do ADR-0007. Se não for aprovado a tempo, a F1 é encerrada sem
  ela e a E9 passa para o início da F2.

Cada entrega:

- é feita em uma branch própria, com o nome indicado;
- gera um PR para a `main`, com commits pequenos em Conventional Commits, feitos somente com autorização;
- só é integrada com o CI verde (a partir da E4) e todos os critérios de aceite verificados;
- atualiza a documentação que altera.

```mermaid
flowchart LR
    E1[E1 Fundação do<br/>repositório] --> E2[E2 Banco e PoC<br/>ADR-0003]
    E1 --> E3[E3 Esqueleto<br/>do backend]
    E2 --> E3
    E3 --> E4[E4 CI e<br/>segurança]
    E4 --> E5[E5 Tenancy<br/>e RLS]
    E5 --> E6[E6 Autenticação<br/>e RBAC]
    E5 --> E7[E7 Fila e<br/>outbox]
    E6 --> E8[E8 Ambiente local<br/>completo]
    E7 --> E8
    E4 --> E9[E9 Frontend<br/>F1-B]
    E6 --> E9
    E8 --> E10[E10 Encerramento<br/>da F1]
    E9 --> E10
```

## 3. Entregas

### E1 — Fundação do repositório

- **Branch:** `chore/repository-foundation`
- **Depende de:** liberação da F1
- **Conteúdo:**
  - `.gitattributes` (`* text=auto eol=lf`) e `.editorconfig` (ADR-0010, ajuste 2).
  - `.env.example` com as variáveis da F1, todas sem valores secretos e documentadas.
  - `Makefile` com alvos iniciais (`help`, `up`, `down`, `test`, `lint`), que crescem a cada entrega.
  - Decisão e registro das versões fixadas de Python, Node, PostgreSQL, PostGIS e TimescaleDB (ADR-0010, ajuste 5).
- **Critérios de aceite:**
  - [ ] `git ls-files --eol` mostra LF em todos os arquivos de texto versionados.
  - [ ] `.env.example` não contém segredos (verificado pelo gitleaks na E4 e por revisão).
  - [ ] Versões registradas na documentação com a justificativa de compatibilidade.

### E2 — Banco de dados e prova de conceito do ADR-0003

- **Branch:** `feature/database-foundation`
- **Depende de:** E1
- **Conteúdo:**
  - Serviço `db` no `docker-compose.yml` com imagem que contenha PostgreSQL, PostGIS e TimescaleDB nas versões fixadas.
  - `infra/db/init/`: criação das extensões; papéis `hidrovia_migrator` (dono dos objetos) e `hidrovia_app`
    (sem propriedade, sem `BYPASSRLS`), conforme ADR-0005.
  - Roteiro de prova de conceito com resultados registrados no ADR-0003.
- **Critérios de aceite:**
  - [ ] `docker compose up db` sobe o banco com as três extensões ativas e *healthcheck* verde.
  - [ ] PoC 1: RLS com `FORCE ROW LEVEL SECURITY` funciona em hypertable, inclusive em *chunks* comprimidos.
  - [ ] PoC 2: comportamento de RLS em agregado contínuo verificado; se não suportado, alternativa por *view* com filtro de organização demonstrada.
  - [ ] PoC 3: chave única `(organization_id, device_id, ts)` aceita em hypertable; `ON CONFLICT DO NOTHING` deduplica.
  - [ ] PoC 4: inserção em lote de 1 milhão de leituras sintéticas com o tempo registrado (referência para RNF-10).
  - [ ] Resultado das PoCs registrado no ADR-0003; se algum item crítico falhar, novo ADR com o plano B antes de seguir.

### E3 — Esqueleto do backend

- **Branch:** `feature/backend-skeleton`
- **Depende de:** E1, E2
- **Conteúdo:**
  - Projeto `backend/` com `uv`, pacote `hidrovia`, `main.py` (API) e `worker.py` (entrada reservada para a E7).
  - `shared/`: configuração (`pydantic-settings`), logs estruturados em JSON com `request_id`, erros no formato RFC 9457,
    sessão de banco assíncrona.
  - *Health checks*: `/health/live` e `/health/ready` (verifica o banco).
  - Alembic configurado para múltiplos schemas, com migração inicial criando os schemas `iam` e `platform`.
  - Ruff, mypy (estrito em `shared/` e `domain/`), pytest com testes unitários e de integração (testcontainers usando a mesma imagem da E2).
  - Contratos do `import-linter` (ADR-0002, ajuste 5).
- **Critérios de aceite:**
  - [ ] `uv run pytest` passa localmente; testes de integração usam banco real em container.
  - [ ] `ruff check`, `ruff format --check`, `mypy` e `lint-imports` sem erros.
  - [ ] `/health/ready` retorna 503 com o banco parado e 200 com ele ativo.
  - [ ] Respostas de erro seguem RFC 9457 (teste automatizado).
  - [ ] OpenAPI disponível em `/api/v1/docs` apenas em ambiente de desenvolvimento.
  - [ ] Nenhum módulo de negócio criado antecipadamente (ADR-0002, ajuste 4).

### E4 — Integração contínua e segurança do repositório

- **Branch:** `chore/ci-pipeline`
- **Depende de:** E3
- **Conteúdo:**
  - `.github/workflows/backend.yml`: Ruff, mypy, import-linter, pytest (unitário e integração com o banco em container).
  - `.github/workflows/security.yml`: gitleaks e `pip-audit`.
  - Job agregador `ci-gate`, sempre executado, que falha se qualquer workflow aplicável falhar (ADR-0010, ajuste 1).
  - Filtros por caminho para evitar execuções desnecessárias.
- **Critérios de aceite:**
  - [ ] Um PR de teste com erro de lint, de tipo ou teste falho é bloqueado pelo `ci-gate`.
  - [ ] Um PR que altera apenas `docs/` passa no `ci-gate` sem rodar os testes do backend.
  - [ ] gitleaks detecta um segredo falso inserido em um PR de teste (que é descartado em seguida).
  - [ ] **Pendência G2 liberada:** o responsável pode exigir o `ci-gate` no ruleset da `main`.

### E5 — Organizações, tenancy e Row-Level Security

- **Branch:** `feature/tenancy-rls`
- **Depende de:** E4
- **Conteúdo:**
  - `iam.organization` (com `is_simulated`) e as regras 1–5 e 8 do ADR-0005.
  - Contexto de organização por transação em um único ponto de `shared/db.py`.
  - Comando administrativo de desenvolvimento para criar a organização demo do Vale das Águas e o primeiro administrador.
- **Critérios de aceite:**
  - [ ] Sem contexto de organização, consultas retornam zero linhas (teste automatizado).
  - [ ] Com o papel `hidrovia_app`, uma consulta SQL direta não lê nem altera dados de outra organização.
  - [ ] O papel `hidrovia_app` não é dono de nenhuma tabela e não possui `BYPASSRLS` (teste que consulta o catálogo do PostgreSQL).
  - [ ] O comando administrativo recusa execução fora do ambiente de desenvolvimento.

### E6 — Autenticação, RBAC, chaves de API e auditoria

- **Branch:** `feature/authentication`
- **Depende de:** E5
- **Conteúdo** (ADR-0006 e suas ressalvas):
  - Usuários, login, *access token* JWT (≤ 15 min), *refresh token* opaco rotativo em cookie `HttpOnly`, `Secure`, `SameSite=Strict`, logout.
  - Hash Argon2id; bibliotecas consolidadas escolhidas e justificadas na documentação, com parâmetros seguros registrados.
  - Papéis como conjuntos de permissões, com a matriz de [03-requisitos.md](03-requisitos.md#matriz-rbac-inicial).
  - Chaves de API (`hv_live_<prefix>_<secret>`), armazenadas como hash, com escopos, expiração e revogação.
  - Trilha de auditoria somente inserção; *rate limiting* no login.
- **Critérios de aceite:** CA-ADM-1, CA-ADM-2, CA-ADM-4 e CA-ADM-5 de [03-requisitos.md](03-requisitos.md#critérios-de-aceite-dos-requisitos-must), mais:
  - [ ] Senhas, tokens e chaves nunca aparecem em logs (teste que captura a saída de log).
  - [ ] Excesso de tentativas de login retorna 429.
  - [ ] Nenhuma criptografia implementada manualmente (revisão de código).

### E7 — Processamento assíncrono: fila e outbox

- **Branch:** `feature/job-queue-outbox`
- **Depende de:** E5
- **Conteúdo** (ADR-0004 e suas ressalvas):
  - Prova de conceito e escolha da biblioteca de fila em PostgreSQL, registrada no ADR-0004.
  - Abstrações `shared/jobs.py` e `shared/events.py`; tabela `platform.outbox_event`; worker com novas tentativas,
    *backoff*, fila de mensagens mortas e jobs agendados.
  - Envelope de evento conforme [08 §4.1](08-contratos-integracao-eventos.md#41-envelope).
- **Critérios de aceite:**
  - [ ] Um job enfileirado na mesma transação de uma gravação não existe se a transação for revertida (teste).
  - [ ] Um evento gravado no outbox é entregue mesmo se o worker for reiniciado no meio do processamento.
  - [ ] Um *handler* executado duas vezes com o mesmo evento produz o mesmo resultado (idempotência).
  - [ ] Um job que falha sempre vai para a fila de mensagens mortas após o número configurado de tentativas.
  - [ ] Nenhum código fora de `shared/` importa a biblioteca de fila diretamente (contrato do import-linter).
  - [ ] Logs expõem métricas mínimas da fila (tamanho, latência, falhas) para os critérios C1–C3 do ADR-0004.

### E8 — Ambiente local completo

- **Branch:** `chore/local-environment`
- **Depende de:** E6, E7
- **Conteúdo:** serviços `api` e `worker` no Docker Compose com *healthchecks*; alvos `make up`, `make test`,
  `make seed-dev`; guia de ambiente local em `docs/runbooks/`.
- **Critérios de aceite:**
  - [ ] Em uma máquina limpa com Docker, `make up` seguido de `make seed-dev` deixa o login do administrador demo funcionando, seguindo apenas o guia.
  - [ ] `make down` remove os containers sem apagar volumes, salvo pedido explícito.
  - [ ] Nenhum segredo real é necessário para rodar o ambiente local.

### E9 — Esqueleto do frontend (F1-B, depende do ADR-0007)

- **Branch:** `feature/frontend-foundation`
- **Depende de:** aprovação do ADR-0007, E4 e E6
- **Conteúdo:**
  - Vite + React + TypeScript estrito, Tailwind, shadcn/ui com tokens da identidade HidrovIA (paleta oficial).
  - Textos em pt-BR externalizados para internacionalização (RNF-52); biblioteca escolhida e registrada.
  - TanStack Query e cliente TypeScript gerado a partir do OpenAPI (RNF-36); ferramenta escolhida e registrada.
  - Tela de login, layout autenticado com a assinatura *by TAVS Systems* e o selo **"Dados simulados"** (RNF-53).
  - Vitest e Testing Library; workflow `frontend.yml` integrado ao `ci-gate`; serviço `web` no Compose.
- **Critérios de aceite:**
  - [ ] Login e logout funcionam contra a API da E6; sessão renovada sem nova senha até o *refresh token* expirar.
  - [ ] `tsc --noEmit`, ESLint, Vitest e build sem erros no CI.
  - [ ] Cliente gerado do OpenAPI; uma mudança incompatível na API quebra o build do frontend.
  - [ ] Contraste WCAG AA verificado nos componentes base (RNF-51).
  - [ ] O selo "Dados simulados" aparece em todas as telas autenticadas da organização demo.

### E10 — Encerramento da Fase 1

- **Branch:** `docs/phase-1-closure`
- **Depende de:** E8 (e E9, se incluída)
- **Conteúdo:** instruções de instalação e execução no README (somente o que foi implementado e validado),
  atualização de `docs/`, registro das bibliotecas escolhidas nos ADRs correspondentes, demonstração da F1.
- **Critérios de aceite:** todos os critérios da seção 5.

## 4. Estratégia de testes da F1

| Tipo | Ferramenta | Escopo na F1 |
|------|-----------|--------------|
| Unitário | pytest | Regras de autenticação, permissões, envelope de eventos, conversões de configuração |
| Integração | pytest + testcontainers (mesma imagem do banco) | RLS, migrações, fila, outbox, endpoints de autenticação |
| Arquitetura | import-linter; testes sobre o catálogo do PostgreSQL | Fronteiras de módulos; papéis e políticas do banco |
| Segurança | gitleaks, pip-audit (e `pnpm audit` na E9) | Segredos e dependências |
| Frontend (E9) | Vitest + Testing Library | Componentes base e fluxo de login |

Testes de integração rodam contra PostgreSQL real; não se usa SQLite nem *mocks* do banco para validar RLS.

## 5. Critérios de conclusão da Fase 1

- [ ] Entregas E1–E8 integradas à `main` (e E9, se o ADR-0007 for aprovado).
- [ ] `ci-gate` exigido no ruleset da `main` (G2).
- [ ] CA-ADM-1 a CA-ADM-5 atendidos e verificados no CI.
- [ ] Resultados das provas de conceito registrados nos ADRs 0003 e 0004; bibliotecas registradas no ADR-0006.
- [ ] README com instruções de instalação validadas em máquina limpa.
- [ ] Nenhum segredo no repositório ou no histórico (gitleaks no histórico completo).
- [ ] Documentação atualizada; nenhuma funcionalidade descrita como concluída sem implementação e validação.

## 6. Riscos específicos da F1

| Risco | Mitigação |
|-------|-----------|
| A imagem com as três extensões não existir na versão desejada | Fixar a versão suportada pela imagem; registrar na E1/E2 |
| RLS incompatível com agregados contínuos | Plano previsto no ADR-0003 (acesso por *views*/funções ou particionamento nativo) |
| Biblioteca de fila não atender a todas as ressalvas do ADR-0004 | Abstração em `shared/jobs.py` permite trocar; troca registrada em novo ADR |
| Escopo da F1 crescer com funcionalidades de negócio | Revisão de cada PR contra a seção 1 deste plano |
| Ambiente Windows gerar problemas de fim de linha ou caminhos | `.gitattributes` na E1; scripts executados dentro de containers |
