# 12 — Plano Detalhado da Fase 1: Esqueleto do Repositório e Plataforma

| Campo | Valor |
|-------|-------|
| Versão | 1.2 |
| Data | 2026-12-18 |
| Status | **Aprovado com ajustes** — ajustes incorporados na versão 1.1. Cada entrega começa somente com autorização expressa do responsável pelo produto; **E1 autorizada em 2026-12-18**, demais entregas não autorizadas |
| Base | ADR-0001, 0002, 0003, 0004, 0005, 0006 e 0010 (aceitos); ADR-0007 pendente (afeta apenas a F1-B) |

**Histórico**

| Versão | Data | Alteração |
|--------|------|-----------|
| 1.0 | 2026-12-18 | Plano proposto |
| 1.1 | 2026-12-18 | Aprovado com ajustes: reprodutibilidade (E1), comparação e licença do TimescaleDB (E2), `ci-gate` com filtros por caminho (E4), matriz de testes de RLS (E5), ciclo de vida de tokens e CSRF (E6), semântica de entrega da fila (E7), encerramento em dois níveis (E10) |
| 1.2 | 2026-12-18 | Correção do critério de reprodução (E1 e A7): `uv sync --frozen` substituído por `uv sync --locked` e `uv lock --check`. Na E1 verificou-se que `--frozen` instala pelo lock **sem verificar** se ele está atualizado e, portanto, não falha com lock desatualizado; `--locked` e `uv lock --check` falham, como o critério exige. Aprovado pelo responsável pelo produto na revisão da E1 |

> Nenhuma entrega começa sem autorização expressa e sem os itens do
> [checklist de liberação](10-riscos-dependencias.md#52-liberação-da-fase-1).

## 1. Objetivo

Ter uma plataforma mínima, segura, reproduzível e testada sobre a qual os módulos de negócio serão construídos:
repositório organizado, banco com extensões validadas, backend com autenticação, autorização e isolamento
por organização, processamento assíncrono confiável, CI obrigatório e, se o ADR-0007 for aprovado, o
esqueleto do frontend.

**Fora do escopo da F1:** cadastro de infraestrutura, simulador, ingestão, detecção, mapas e qualquer
funcionalidade de negócio (F2 em diante). MinIO entra na F3 e Mailpit na F7.

## 2. Organização em entregas

A F1 é dividida em duas trilhas:

- **F1-A — Plataforma e backend** (E1–E8): depende apenas de ADRs já aceitos.
- **F1-B — Frontend** (E9): depende da aprovação do ADR-0007.

A Fase 1 pode ser encerrada em dois níveis (ver [E10](#e10--encerramento-da-fase-1)): **F1-A** (E1–E8) ou
**F1 completa** (E1–E9).

Cada entrega:

- começa somente com autorização expressa;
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
    E9 -.-> E10
```

A seta pontilhada indica que a E9 só entra no encerramento se o ADR-0007 for aprovado.

## 3. Entregas

### E1 — Fundação do repositório e reprodutibilidade

- **Branch:** `chore/repository-foundation`
- **Depende de:** liberação da F1
- **Conteúdo:**
  - `.gitattributes` (`* text=auto eol=lf`) e `.editorconfig` (ADR-0010, ajuste 2).
  - `.env.example` com as variáveis da F1, todas sem valores secretos e documentadas.
  - `Makefile` com alvos iniciais (`help`, `up`, `down`, `test`, `lint`), que crescem a cada entrega.
  - **Projeto Python do backend criado já na E1**, contendo apenas as ferramentas de desenvolvimento
    (Ruff, mypy, pytest, import-linter), para que o `uv.lock` exista desde a primeira entrega. As dependências
    de aplicação (FastAPI etc.) entram na E3. *Justificativa:* o ajuste exige o lock na E1; criar o projeto
    mais cedo não altera a arquitetura.
  - **Registro de versões fixadas** em `docs/runbooks/versoes.md` (ADR-0010, ajuste 5):

    | Item | Onde fica fixado |
    |------|------------------|
    | Python | `.python-version` e `requires-python` no `pyproject.toml` |
    | Dependências Python | `uv.lock` (versionado) |
    | Node e pnpm (E9) | `.nvmrc`/`engines` e `packageManager` no `package.json` |
    | Dependências JS (E9) | `pnpm-lock.yaml` (versionado) |
    | Imagem do banco | Tag de versão **e** digest (`@sha256:…`) no Compose e no CI |
    | Ações do GitHub (E4) | Fixadas por SHA de commit, não por tag |

  - **Guia de reprodução do ambiente** em `docs/runbooks/ambiente-local.md`: pré-requisitos com versões,
    instalação do `uv`, `uv sync --locked`, `uv lock --check`, verificação das versões instaladas, e como atualizar uma dependência
    de forma controlada (atualizar lock, rodar testes, PR próprio).
- **Critérios de aceite:**
  - [ ] `git ls-files --eol` mostra LF em todos os arquivos de texto versionados.
  - [ ] `uv.lock` versionado; `uv sync --locked` funciona em máquina limpa; `uv sync --locked` e `uv lock --check`
    falham se o lock estiver desatualizado. *(Critério corrigido na v1.2; antes: `uv sync --frozen`.)*
  - [ ] Versões registradas em `docs/runbooks/versoes.md`, com a justificativa de compatibilidade de cada uma.
  - [ ] Seguindo apenas o guia, outra pessoa (ou uma máquina limpa) reproduz o ambiente de ferramentas.
  - [ ] `.env.example` não contém segredos.

### E2 — Banco de dados, TimescaleDB e provas de conceito do ADR-0003

- **Branch:** `feature/database-foundation`
- **Depende de:** E1
- **Conteúdo:**
  - Serviço `db` no `docker-compose.yml` com imagem que contenha PostgreSQL, PostGIS e TimescaleDB, fixada por versão e digest.
  - `infra/db/init/`: criação das extensões; papéis `hidrovia_migrator` (dono dos objetos) e `hidrovia_app`
    (sem propriedade, sem `BYPASSRLS`), conforme ADR-0005.
  - **Registro de compatibilidade** no ADR-0003: versões de PostgreSQL, PostGIS e TimescaleDB escolhidas, matriz
    oficial de compatibilidade consultada e data da consulta.
  - **Restrições de licença** no ADR-0003: classificação de cada recurso usado como Apache-2.0 ou TSL (Community),
    conforme a documentação oficial da versão escolhida, e o que cada licença permite ou proíbe para o HidrovIA.
  - **Comparação TimescaleDB × particionamento nativo**, com medições no mesmo hardware e com os mesmos dados:

    | Critério | Como medir |
    |----------|-----------|
    | Ingestão em lote | Tempo para inserir 1 milhão de leituras com deduplicação |
    | Consulta de agregação | Vazão horária por setor em 30 dias; vazão mínima noturna em 30 dias |
    | Armazenamento | Tamanho após 12 meses simulados, com e sem compressão |
    | Manutenção | Criação de partições, retenção e atualização de agregados: automática ou código próprio |
    | Compatibilidade com RLS | Resultado das PoCs 1 e 2 em cada abordagem |
    | Hospedagem e licença | Disponibilidade em provedores gerenciados; restrições de licença |
    | Esforço de migração | O que mudaria para trocar de abordagem depois |

  - **Regra de não dependência** (ADR-0003, ressalva 2): recursos do TimescaleDB ficam confinados às migrações e
    à camada de infraestrutura do módulo de telemetria; código de domínio e de aplicação não chama funções do
    TimescaleDB. Quando houver equivalente nativo com o mesmo resultado (ex.: `date_bin` no lugar de `time_bucket`),
    usa-se o nativo. Qualquer recurso exclusivo além dos listados no ADR-0003 exige justificativa em novo ADR.
- **Critérios de aceite:**
  - [ ] `docker compose up db` sobe o banco com as três extensões ativas e *healthcheck* verde.
  - [ ] **PoC 1:** RLS com `FORCE ROW LEVEL SECURITY` funciona em hypertable, inclusive em *chunks* comprimidos.
  - [ ] **PoC 2:** comportamento de RLS em agregado contínuo verificado; se não suportado, a alternativa por *view* com filtro de organização é demonstrada.
  - [ ] **PoC 3:** chave única `(organization_id, device_id, ts)` aceita em hypertable; `ON CONFLICT DO NOTHING` deduplica.
  - [ ] **PoC 4:** inserção em lote de 1 milhão de leituras sintéticas, com o tempo registrado (referência para RNF-10).
  - [ ] Resultados das quatro PoCs, compatibilidade de versões, classificação de licenças e comparação com particionamento nativo registrados no ADR-0003.
  - [ ] Recomendação explícita no ADR-0003: manter TimescaleDB ou adotar o plano B. Se algum item crítico falhar, novo ADR com o plano B antes de seguir para a E3.

### E3 — Esqueleto do backend

- **Branch:** `feature/backend-skeleton`
- **Depende de:** E1, E2
- **Conteúdo:**
  - Dependências de aplicação adicionadas ao projeto criado na E1 (lock atualizado); pacote `hidrovia`, `main.py` (API) e `worker.py` (entrada reservada para a E7).
  - `shared/`: configuração (`pydantic-settings`), logs estruturados em JSON com `request_id`, erros no formato RFC 9457,
    sessão de banco assíncrona.
  - *Health checks*: `/health/live` e `/health/ready` (verifica o banco).
  - Alembic configurado para múltiplos schemas, com migração inicial criando os schemas `iam` e `platform`.
  - Ruff, mypy (estrito em `shared/` e `domain/`), pytest com testes unitários e de integração (testcontainers usando a mesma imagem e digest da E2).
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
- **Desenho do `ci-gate`** (ADR-0010, ajuste 1):
  - Um único workflow `ci.yml`, disparado em **todo** PR e em todo *push* na `main`, **sem filtros `paths:` no gatilho**.
    Filtros no gatilho fazem o workflow não rodar, e uma verificação obrigatória que não roda fica pendente para sempre.
  - Primeiro job (`changes`): calcula quais áreas mudaram (`backend/`, `frontend/`, `infra/`, `docs/`, `.github/`)
    comparando com a base do PR, com script próprio sobre `git diff` (sem ação de terceiros; se uma ação for usada,
    fixada por SHA).
  - Jobs de verificação (`backend`, `frontend` na E9, `security`) executam com `if:` conforme as áreas alteradas.
    Mudanças em `.github/` ou em arquivos de dependências disparam todos os jobs.
  - Job `ci-gate`, com `if: always()` e `needs` em todos os jobs: **passa** se cada job terminou em `success` ou `skipped`;
    **falha** se algum terminou em `failure` ou `cancelled`, ou se o job `changes` falhou.
  - `security` (gitleaks e `pip-audit`) roda em todo PR, independentemente da área alterada.
  - O ruleset exige **apenas** o `ci-gate` (pendência G2).
- **Critérios de aceite** (cada cenário em um PR de teste, descartado depois):

  | Cenário | Resultado esperado |
  |---------|--------------------|
  | Alteração somente em `backend/`, tudo correto | `backend` e `security` executam; `ci-gate` **passa** |
  | Alteração somente em `docs/` | `backend` é ignorado (`skipped`); `ci-gate` **passa** e não fica pendente |
  | Teste do backend falhando | `ci-gate` **falha** |
  | Erro de lint ou de tipo | `ci-gate` **falha** |
  | Segredo falso inserido | `security` e `ci-gate` **falham** |
  | Alteração em `.github/workflows/` | Todos os jobs executam |
  | Job cancelado manualmente | `ci-gate` **falha** |

  - [ ] Todos os cenários acima verificados, com links das execuções registrados no PR da E4.
  - [ ] Nenhuma verificação obrigatória fica em estado "Expected — Waiting for status" em PRs de documentação.
  - [ ] **Pendência G2 liberada:** o responsável pode exigir o `ci-gate` no ruleset da `main`.

### E5 — Organizações, tenancy e Row-Level Security

- **Branch:** `feature/tenancy-rls`
- **Depende de:** E4
- **Conteúdo:**
  - `iam.organization` (com `is_simulated`) e as regras obrigatórias do ADR-0005.
  - Contexto de organização por transação em um único ponto de `shared/db.py`.
  - Contexto organizacional para jobs (preparado aqui e exercitado na E7).
  - Comando administrativo de desenvolvimento para criar a organização demo do Vale das Águas e o primeiro administrador.
- **Matriz de testes de isolamento** (duas organizações, A e B, com dados em todas as tabelas de cliente):

  | # | Cenário | Resultado esperado |
  |---|---------|--------------------|
  | T1 | Consulta sem contexto de organização | Zero linhas, sem erro |
  | T2 | Contexto A lendo dados de B (SQL direto com `hidrovia_app`) | Zero linhas |
  | T3 | Contexto A alterando ou apagando dados de B | Nenhuma linha afetada |
  | T4 | Contexto A inserindo linha com `organization_id` de B | Rejeitado pela política (`WITH CHECK`) |
  | T5 | Endpoints de listagem e detalhe autenticados como A | Nenhum dado de B; detalhe de B retorna 404 |
  | T6 | Conexão reutilizada pelo *pool*: transação de A seguida de transação de B na mesma conexão (pool de tamanho 1) | Segunda transação vê apenas B; nenhum contexto residual |
  | T7 | Transação de A interrompida por erro e seguida de B na mesma conexão | Nenhum contexto residual após o *rollback* |
  | T8 | Job executado com contexto de A | Acessa apenas dados de A |
  | T9 | Job enfileirado sem `organization_id` | Rejeitado antes de acessar dados |
  | T10 | Catálogo do PostgreSQL: dono das tabelas, `FORCE ROW LEVEL SECURITY`, `BYPASSRLS` | `hidrovia_app` não é dono; todas as tabelas de cliente com RLS forçada; nenhum papel da aplicação com `BYPASSRLS` |
  | T11 | Nova tabela de cliente criada sem política RLS | Teste de arquitetura falha (verificação automática sobre o catálogo) |

- **Cobertura das regras do ADR-0005:**

  | Regra | Verificada por |
  |-------|----------------|
  | 1 — Papel sem propriedade, `FORCE ROW LEVEL SECURITY`, migrador separado | T10, T11 |
  | 2 — `current_setting(..., true)`: sem contexto, zero linhas | T1 |
  | 3 — Contexto por transação em ponto único | T6, T7 e teste de arquitetura (nenhum outro ponto define o contexto) |
  | 4 — Sem `BYPASSRLS`; jobs por organização | T8, T9, T10 |
  | 5 — `UNIQUE (organization_id, code)` | Teste: mesmo código em A e B é aceito; repetido em A é rejeitado |
  | 6 — `user.email` único global | Teste de restrição (E6) |
  | 7 — Agregados contínuos | Resultado da PoC 2 (E2); testes entram na F3, quando existirem agregados |
  | 8 — Storage e eventos | Eventos: E7 (*handlers* definem contexto); storage: F3, quando o MinIO for introduzido |

- **Critérios de aceite:**
  - [ ] T1–T11 automatizados e executados no CI.
  - [ ] Regras 1–6 do ADR-0005 verificadas na E5/E6; regras 7 e 8 com verificação planejada e registrada.
  - [ ] O comando administrativo recusa execução fora do ambiente de desenvolvimento.

### E6 — Autenticação, RBAC, chaves de API e auditoria

- **Branch:** `feature/authentication`
- **Depende de:** E5
- **Conteúdo** (ADR-0006 e suas ressalvas):
  - Usuários, login e logout; *access token* JWT (≤ 15 min) enviado no cabeçalho `Authorization` e mantido apenas em memória no navegador.
  - **Ciclo de vida do *refresh token*:**
    - opaco, armazenado como hash, em cookie `HttpOnly`, `Secure`, `SameSite=Strict`, com caminho restrito ao endpoint de renovação;
    - **rotação** a cada uso: o token usado é invalidado e um novo é emitido na mesma "família";
    - **detecção de reutilização**: apresentar um token já rotacionado revoga toda a família (todas as sessões derivadas) e gera evento de auditoria;
    - **revogação** no logout, na desativação do usuário e na troca de senha;
    - expiração absoluta da família, independentemente de rotações.
  - **Proteção CSRF e validação de origem:** os endpoints que dependem de cookie (renovação e logout) exigem
    `Origin` (ou `Referer`) presente na lista de origens permitidas e um cabeçalho personalizado que formulários
    de outros sites não conseguem enviar; CORS restrito às mesmas origens, com credenciais. Os demais endpoints
    usam apenas o cabeçalho `Authorization` e não dependem de cookie.
  - **Rotação das chaves de assinatura JWT:** cada chave tem identificador (`kid`) no cabeçalho do token; o serviço
    assina com a chave ativa e aceita também as chaves anteriores até expirar o maior tempo de vida de um token
    emitido com elas. Chaves vêm de variáveis de ambiente ou gerenciador de segredos, nunca do repositório.
    Procedimento de rotação documentado em `docs/runbooks/`. O algoritmo de assinatura é escolhido e justificado nesta
    entrega (ADR-0006, ressalva 2).
  - Hash Argon2id; bibliotecas consolidadas escolhidas e justificadas, com parâmetros registrados (ADR-0006, ressalvas 1–2).
  - Papéis como conjuntos de permissões, com a matriz de [03-requisitos.md](03-requisitos.md#matriz-rbac-inicial).
  - Chaves de API (`hv_live_<prefix>_<secret>`), armazenadas como hash, com escopos, expiração e revogação.
  - Trilha de auditoria somente inserção; *rate limiting* no login.
  - **Higiene de logs:** filtro que remove ou mascara `Authorization`, `Cookie`, `Set-Cookie`, senhas, tokens e chaves
    em qualquer log, inclusive em mensagens de exceção.
- **Critérios de aceite:** CA-ADM-1, CA-ADM-2, CA-ADM-4 e CA-ADM-5 de [03-requisitos.md](03-requisitos.md#critérios-de-aceite-dos-requisitos-must), mais:
  - [ ] Renovação gera novo *refresh token* e invalida o anterior.
  - [ ] Reutilizar um *refresh token* rotacionado retorna 401, revoga a família inteira e gera registro de auditoria.
  - [ ] Logout, desativação do usuário e troca de senha revogam as sessões correspondentes.
  - [ ] Renovação com `Origin` não permitido, sem `Origin`/`Referer` ou sem o cabeçalho personalizado retorna 403.
  - [ ] Token assinado com chave anterior ainda válida é aceito; com chave removida ou `kid` desconhecido, 401.
  - [ ] Chave de API revogada retorna 401 na requisição seguinte; chave expirada retorna 401; a chave só é exibida uma vez.
  - [ ] Teste que captura toda a saída de log durante login, renovação, falha de autenticação e uso de chave de API não encontra senha, token, cookie ou segredo de chave.
  - [ ] Excesso de tentativas de login retorna 429.
  - [ ] Nenhuma criptografia implementada manualmente (revisão de código).

### E7 — Processamento assíncrono: fila e outbox

- **Branch:** `feature/job-queue-outbox`
- **Depende de:** E5
- **Conteúdo** (ADR-0004 e suas ressalvas):
  - Prova de conceito e escolha da biblioteca de fila em PostgreSQL, registrada no ADR-0004, avaliada pelos requisitos abaixo.
  - Abstrações `shared/jobs.py` e `shared/events.py`; tabela `platform.outbox_event`; worker com jobs agendados.
  - Envelope de evento conforme [08 §4.1](08-contratos-integracao-eventos.md#41-envelope).
- **Semântica definida:**

  | Tema | Definição |
  |------|-----------|
  | Garantia de entrega | **Pelo menos uma vez**, para jobs e eventos. Duplicatas são possíveis e tratadas pela idempotência |
  | Idempotência | Todo *handler* registra o `id` do evento ou a chave do job processado (tabela de processados ou chave natural) e ignora repetições |
  | Jobs abandonados | O worker mantém *heartbeat* do job em execução; job sem *heartbeat* além do tempo limite volta à fila e conta como tentativa |
  | Concorrência | Número de jobs simultâneos configurável por worker e por fila; retirada com `FOR UPDATE SKIP LOCKED` (ou mecanismo equivalente da biblioteca); jobs que não podem rodar em paralelo sobre o mesmo recurso usam chave de exclusividade (ex.: um job de detecção por setor por vez) |
  | Novas tentativas | *Backoff* exponencial com *jitter* completo (`espera = aleatório(0, min(teto, base × 2^tentativa))`), com número máximo de tentativas e teto de espera configuráveis por tipo de job |
  | Fila de mensagens mortas | Após o máximo de tentativas, o job vai para a fila de mensagens mortas com o último erro; nada é descartado em silêncio |
  | Reprocessamento | Somente por comando administrativo explícito, por job ou por filtro (tipo, período), registrado na auditoria; seguro porque os *handlers* são idempotentes. Fila de mensagens mortas não vazia gera alerta nos logs; retenção configurável |
  | Outbox | Publicação em ordem por agregado (`subject`); evento marcado como publicado só após a entrega ao *handler*; limpeza periódica de eventos publicados |
  | Contexto organizacional | Todo job e evento carrega `organization_id`; o worker define o contexto antes de executar (testes T8 e T9 da E5) |

- **Critérios de aceite:**
  - [ ] Um job enfileirado na mesma transação de uma gravação não existe se a transação for revertida.
  - [ ] Um evento gravado no outbox é entregue mesmo se o worker for reiniciado no meio do processamento.
  - [ ] Um *handler* executado duas vezes com o mesmo evento produz o mesmo resultado.
  - [ ] Um worker encerrado à força durante um job: o job é recuperado e concluído por outro worker após o tempo limite.
  - [ ] Dois workers não executam simultaneamente jobs com a mesma chave de exclusividade.
  - [ ] Os intervalos entre tentativas seguem a fórmula com *jitter* e respeitam o teto (teste com relógio e aleatoriedade controlados).
  - [ ] Um job que falha sempre vai para a fila de mensagens mortas após o número configurado de tentativas; o comando de reprocessamento o executa novamente e registra auditoria.
  - [ ] Nenhum código fora de `shared/` importa a biblioteca de fila diretamente (contrato do import-linter).
  - [ ] Logs expõem métricas mínimas da fila (tamanho, latência, falhas, mensagens mortas) para os critérios C1–C3 do ADR-0004.

### E8 — Ambiente local completo

- **Branch:** `chore/local-environment`
- **Depende de:** E6, E7
- **Conteúdo:** serviços `api` e `worker` no Docker Compose com *healthchecks*; alvos `make up`, `make test`,
  `make seed-dev`; guia de ambiente local atualizado em `docs/runbooks/`.
- **Critérios de aceite:**
  - [ ] Em uma máquina limpa com Docker, `make up` seguido de `make seed-dev` deixa o login do administrador demo funcionando, seguindo apenas o guia.
  - [ ] `make down` remove os containers sem apagar volumes, salvo pedido explícito.
  - [ ] Nenhum segredo real é necessário para rodar o ambiente local.

### E9 — Esqueleto do frontend (F1-B, depende do ADR-0007)

- **Branch:** `feature/frontend-foundation`
- **Depende de:** aprovação do ADR-0007, E4 e E6
- **Conteúdo:**
  - Vite + React + TypeScript estrito, Tailwind, shadcn/ui com tokens da identidade HidrovIA (paleta oficial).
  - `pnpm-lock.yaml` versionado; versões de Node e pnpm fixadas (E1).
  - Textos em pt-BR externalizados para internacionalização (RNF-52); biblioteca escolhida e registrada.
  - TanStack Query e cliente TypeScript gerado a partir do OpenAPI (RNF-36); ferramenta escolhida e registrada.
  - Tela de login, layout autenticado com a assinatura *by TAVS Systems* e o selo **"Dados simulados"** (RNF-53).
  - Fluxo de sessão compatível com a E6: *access token* só em memória; renovação com o cabeçalho anti-CSRF.
  - Vitest e Testing Library; job `frontend` no `ci.yml`, integrado ao `ci-gate`; serviço `web` no Compose.
- **Critérios de aceite:**
  - [ ] Login e logout funcionam contra a API da E6; sessão renovada sem nova senha até a expiração da família de tokens.
  - [ ] `tsc --noEmit`, ESLint, Vitest e build sem erros no CI.
  - [ ] Cliente gerado do OpenAPI; uma mudança incompatível na API quebra o build do frontend.
  - [ ] Contraste WCAG AA verificado nos componentes base (RNF-51).
  - [ ] O selo "Dados simulados" aparece em todas as telas autenticadas da organização demo.

### E10 — Encerramento da Fase 1

- **Branch:** `docs/phase-1-closure`
- **Depende de:** E8 (encerramento F1-A) ou E8 e E9 (F1 completa)
- **Conteúdo:** instruções de instalação e execução no README (somente o que foi implementado e validado),
  atualização de `docs/`, registro das bibliotecas escolhidas nos ADRs correspondentes, demonstração da F1 e
  relatório de encerramento com a evidência de cada critério.

**Dois níveis de encerramento:**

| Nível | Entregas | Quando se aplica |
|-------|----------|------------------|
| **F1-A** | E1–E8 | ADR-0007 não aprovado ou E9 adiada. A E9 passa para o início da F2, registrada no roadmap |
| **F1 completa** | E1–E9 | ADR-0007 aprovado e E9 concluída |

## 4. Estratégia de testes da F1

| Tipo | Ferramenta | Escopo na F1 |
|------|-----------|--------------|
| Unitário | pytest | Regras de autenticação, permissões, envelope de eventos, cálculo de *backoff* |
| Integração | pytest + testcontainers (mesma imagem e digest do banco) | RLS (T1–T11), migrações, fila, outbox, ciclo de vida de tokens |
| Arquitetura | import-linter; testes sobre o catálogo do PostgreSQL | Fronteiras de módulos; papéis, propriedade e políticas do banco |
| Segurança | gitleaks, pip-audit (e `pnpm audit` na E9); testes de logs | Segredos, dependências, credenciais em logs |
| CI | PRs de teste (cenários da E4) | Comportamento do `ci-gate` |
| Frontend (E9) | Vitest + Testing Library | Componentes base e fluxo de login |

Testes de integração rodam contra PostgreSQL real; não se usa SQLite nem *mocks* do banco para validar RLS.

## 5. Critérios de conclusão da Fase 1

### 5.1 Validados automaticamente (CI)

| # | Critério | Encerramento |
|---|----------|--------------|
| A1 | `ci-gate` verde na `main` após a última entrega | F1-A e F1 completa |
| A2 | Lint, formatação, tipos e contratos do import-linter sem erros | F1-A e F1 completa |
| A3 | Testes T1–T11 de isolamento (E5) | F1-A e F1 completa |
| A4 | CA-ADM-1, 2, 4 e 5 e os testes de tokens, CSRF, rotação de chaves e logs (E6) | F1-A e F1 completa |
| A5 | Testes de fila e outbox (E7): transação, recuperação, concorrência, *backoff*, fila de mensagens mortas, idempotência | F1-A e F1 completa |
| A6 | gitleaks sem achados, inclusive no histórico completo; pip-audit sem vulnerabilidades altas não tratadas | F1-A e F1 completa |
| A7 | `uv lock --check`, `uv sync --locked` e build com locks válidos | F1-A e F1 completa |
| A8 | Testes, tipos, lint e build do frontend; `pnpm audit` | Somente F1 completa |

### 5.2 Verificados manualmente (com evidência registrada no relatório de encerramento)

| # | Critério | Evidência | Encerramento |
|---|----------|-----------|--------------|
| M1 | Ambiente reproduzido em máquina limpa seguindo apenas o README e os guias | Registro da execução (sistema, versões, tempo) | F1-A e F1 completa |
| M2 | Resultados das PoCs, compatibilidade, licença e comparação registrados no ADR-0003, com recomendação | Link para o ADR | F1-A e F1 completa |
| M3 | Biblioteca de fila e semântica registradas no ADR-0004; bibliotecas e parâmetros de segurança registrados no ADR-0006 | Links para os ADRs | F1-A e F1 completa |
| M4 | Cenários de CI da E4 executados | Links das execuções | F1-A e F1 completa |
| M5 | `ci-gate` exigido no ruleset da `main` (G2) | Captura ou exportação do ruleset | F1-A e F1 completa |
| M6 | Revisão de código: nenhuma criptografia manual; nenhuma funcionalidade de negócio fora do escopo | Comentário de revisão no PR | F1-A e F1 completa |
| M7 | Documentação atualizada; nada descrito como concluído sem implementação e validação | Revisão do responsável | F1-A e F1 completa |
| M8 | Contraste WCAG AA e selo "Dados simulados" nas telas | Capturas de tela e verificação de contraste | Somente F1 completa |
| M9 | Demonstração aprovada pelo responsável pelo produto | Registro da aprovação | F1-A e F1 completa |

## 6. Riscos específicos da F1

| Risco | Mitigação |
|-------|-----------|
| A imagem com as três extensões não existir na versão desejada | Fixar a versão suportada pela imagem; registrar na E1/E2 |
| RLS incompatível com agregados contínuos | Plano previsto no ADR-0003 (acesso por *views*/funções ou particionamento nativo) |
| Dependência excessiva do TimescaleDB | Regra de não dependência da E2; comparação com particionamento nativo registrada |
| Biblioteca de fila não atender à semântica da E7 | Abstração em `shared/jobs.py` permite trocar; troca registrada em novo ADR |
| Verificação obrigatória pendente em PRs de documentação | Desenho do `ci-gate` sem filtros no gatilho e cenários de teste da E4 |
| Escopo da F1 crescer com funcionalidades de negócio | Revisão de cada PR contra a seção 1 deste plano |
| Ambiente Windows gerar problemas de fim de linha ou caminhos | `.gitattributes` na E1; scripts executados dentro de containers |
