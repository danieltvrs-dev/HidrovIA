# ADR-0005 — Multitenancy com schema compartilhado e Row-Level Security

- **Status:** Proposto
- **Data:** 2026-12-18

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
