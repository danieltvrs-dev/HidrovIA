# ADR-0005 — Multitenancy com schema compartilhado e Row-Level Security

- **Status:** Aceito com ajustes
- **Data:** 2026-12-18
- **Histórico:** 2026-12-18 proposto → 2026-12-18 revisão técnica (recomendação: aceitar com ajustes) → 2026-12-18 **aceito com ajustes** pelo responsável pelo produto

## Contexto

O produto deve evoluir para SaaS atendendo várias companhias. Dados de uma organização nunca podem
ser vistos por outra. Ao mesmo tempo, o MVP deve continuar simples.

## Alternativas

| Opção | Prós | Contras |
|-------|------|---------|
| **A. Tabelas compartilhadas + `organization_id` + RLS** | Simples de operar e migrar; uma única migração; RLS é segunda barreira no banco | Exige rigor em toda tabela; vizinho barulhento |
| B. Schema por organização | Isolamento forte | Migrações N vezes; complexidade com hypertables e agregados contínuos |
| C. Banco por organização | Isolamento máximo | Custo e operação altos; prematuro |

## Decisão

**Opção A.**

- Toda tabela de dados de cliente tem `organization_id NOT NULL` e índice que começa por ele quando apropriado.
- **Camada 1 (aplicação):** a organização vem do token/chave autenticada e é aplicada por repositórios — nunca do corpo da requisição.
- **Camada 2 (banco):** políticas RLS em todas as tabelas de cliente usando `current_setting('app.current_org')`, definida por transação (`SET LOCAL`). A aplicação conecta com um papel **sem** `BYPASSRLS`; migrações usam papel separado.
- Testes automatizados de isolamento entre duas organizações em todos os endpoints de listagem e detalhe.
- A organização de demonstração tem `is_simulated = true`.

## Consequências

- Esquecer `SET LOCAL` resulta em zero linhas (falha segura), não em vazamento.
- Jobs do worker precisam carregar `organization_id` e definir o contexto antes de acessar dados.
- Se um cliente exigir isolamento físico, a opção C pode ser oferecida como implantação dedicada, mantendo o mesmo código.

## Revisão técnica (2026-12-18)

**Decisão recomendada:** aceitar com ajustes — tabelas compartilhadas com `organization_id` e RLS como
segunda barreira.

**Justificativa:** é a opção com menor custo operacional que ainda oferece defesa em profundidade.
Schema por organização é incompatível na prática com hypertables e agregados contínuos (cada organização
multiplicaria objetos e migrações), e banco por organização é prematuro.

**Alternativas:** schema por organização e banco por organização — detalhadas acima. O banco por organização
continua possível como implantação dedicada, com o mesmo código.

**Consequências:** todo acesso a dados exige contexto de organização; o isolamento passa a ser testável no
banco, e não apenas no código.

**Pontos frágeis encontrados e ajustes propostos:**

| # | Ponto | Ajuste |
|---|-------|--------|
| 1 | O dono de uma tabela ignora RLS por padrão | A aplicação conecta com papel que **não** é dono das tabelas; tabelas com `FORCE ROW LEVEL SECURITY`; migrações usam papel separado |
| 2 | "Esquecer o contexto resulta em zero linhas" só vale se a política tratar a ausência de configuração | Políticas usam `current_setting('app.current_org', true)`, que retorna nulo sem erro, resultando em zero linhas |
| 3 | Contexto precisa valer por transação, inclusive com *pool* de conexões | Definir com `set_config(..., true)` (equivalente a `SET LOCAL`) no início de cada transação, por um único ponto em `shared/db.py` |
| 4 | Jobs de plataforma precisam percorrer organizações | O worker lista organizações por função restrita do schema `iam` e processa cada uma com seu próprio contexto; nenhum papel da aplicação recebe `BYPASSRLS` |
| 5 | Códigos de negócio únicos globalmente impediriam organizações de usar os mesmos códigos | Unicidade `(organization_id, code)` (registrado no [modelo de dados](../06-modelo-de-dados.md#1-convenções)) |
| 6 | `user.email` único global: uma pessoa não pode pertencer a duas organizações | Aceitável no MVP (um usuário, uma organização); revisar quando houver SSO |
| 7 | Agregados contínuos e RLS | Depende da prova de conceito do ADR-0003 |
| 8 | Dados em object storage e eventos | Prefixo por organização nos objetos; eventos carregam `organizationid` e *handlers* definem o contexto antes de acessar dados |

## Aceitação (2026-12-18)

Decisão aceita pelo responsável pelo produto, com os ajustes 1–8 da revisão técnica incorporados como
**regras obrigatórias**:

1. Papel da aplicação sem propriedade das tabelas; `FORCE ROW LEVEL SECURITY` em todas as tabelas de cliente;
   migrações com papel separado.
2. Políticas com `current_setting('app.current_org', true)`: ausência de contexto resulta em zero linhas.
3. Contexto definido por transação (`set_config(..., true)`), em um único ponto de `shared/db.py`.
4. Nenhum papel da aplicação ou do worker possui `BYPASSRLS`; jobs de plataforma processam cada organização com o próprio contexto.
5. Unicidade de códigos de negócio por organização: `UNIQUE (organization_id, code)`.
6. `user.email` único global no MVP (um usuário, uma organização); revisão obrigatória ao introduzir SSO.
7. Acesso a agregados contínuos conforme o resultado da prova de conceito do ADR-0003.
8. Objetos no storage com prefixo por organização; eventos carregam `organizationid` e *handlers* definem o contexto.

Critério de verificação: os testes de isolamento de CA-ADM-3 ([03-requisitos.md](../03-requisitos.md#critérios-de-aceite-dos-requisitos-must)) executam no CI desde a F1.
