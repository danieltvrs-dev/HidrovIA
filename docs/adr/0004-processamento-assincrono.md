# ADR-0004 — Processamento assíncrono com fila em PostgreSQL e outbox; Kafka adiado

- **Status:** Aceito com ressalvas
- **Data:** 2026-12-18
- **Revisão:** 2026-12-18 — aprovado pelo responsável pelo produto (decisão Q2). Ver [Ressalvas](#ressalvas-da-aprovação).

## Contexto

Ingestão, validação, agregação, detecção e notificações devem rodar fora do ciclo da requisição HTTP,
com novas tentativas e sem perda de mensagens. Mudanças de estado (ex.: incidente criado) precisam gerar
eventos de forma confiável. O prompt do projeto prevê Kafka "quando introduzido".

## Alternativas

| Opção | Prós | Contras |
|-------|------|---------|
| **A. Fila de jobs em PostgreSQL (ex.: Procrastinate) + outbox transacional** | Nenhuma infra nova; job enfileirado na mesma transação dos dados (atomicidade); agendamento periódico incluído | Vazão menor que um broker dedicado; carga extra no banco |
| B. Celery/Dramatiq + Redis | Ecossistema maduro, alta vazão | Mais um serviço; enfileirar e gravar dados não são atômicos sem outbox |
| C. Kafka desde o início | Streaming, replay, múltiplos consumidores | Complexidade operacional e cognitiva sem volume que justifique no MVP |

## Decisão

**Opção A para o MVP.**

1. **Outbox transacional:** cada mudança de estado relevante grava `platform.outbox_event` na mesma transação.
2. **Despacho:** o worker lê o outbox e entrega eventos aos *handlers* inscritos (in-process) e enfileira jobs.
3. **Fila de jobs em PostgreSQL** para trabalho assíncrono e agendado, com novas tentativas, *backoff* e fila de mensagens mortas. A biblioteca concreta (Procrastinate ou equivalente) será confirmada na Fase 1 por prova de conceito; o código de domínio depende apenas da abstração em `shared/jobs.py`.
4. **Envelope de evento compatível com CloudEvents** ([contratos](../08-contratos-integracao-eventos.md#4-eventos-de-domínio)), para que Kafka possa ser introduzido trocando o publicador do outbox.

### Critérios para migração a um broker dedicado

A fila em PostgreSQL deve ser reavaliada (novo ADR) quando **qualquer** critério abaixo for observado de forma sustentada:

| # | Critério | Medição | Broker indicado |
|---|----------|---------|-----------------|
| C1 | Ingestão contínua acima de ~5.000 leituras/s | Métrica de vazão da ingestão | Kafka |
| C2 | Latência p95 entre enfileirar e iniciar o job acima de 30 s com workers ociosos no banco | Métrica da fila | Broker de filas (ex.: RabbitMQ) ou Kafka |
| C3 | Tabelas de fila/outbox degradando consultas operacionais (bloqueios, *bloat*, uso de I/O) | Monitoramento do PostgreSQL | Qualquer broker dedicado |
| C4 | Necessidade de *replay* de streams ou retenção longa de eventos | Requisito de produto | Kafka |
| C5 | Consumidores externos independentes ou extração de um módulo como serviço | Decisão de arquitetura | Kafka |

O critério C1 refere-se ao volume previsto no perfil de carga; os valores serão revisados com os benchmarks da F3.

## Consequências

- Garantia "pelo menos uma vez": todos os *handlers* devem ser idempotentes.
- Banco é ponto único para dados e filas — monitorar tamanho de tabelas de fila e outbox (limpeza periódica).
- A introdução de Kafka será um ADR próprio, substituindo parcialmente este.

## Ressalvas da aprovação

A aprovação (Q2) vale para o **MVP** e está condicionada a:

1. **Prova de conceito na F1** confirmando a biblioteca de fila (enfileiramento transacional, novas tentativas, *backoff*, fila de mensagens mortas, jobs agendados). Se a biblioteca escolhida não atender, a troca é registrada em novo ADR.
2. **Isolamento por abstração:** o código de domínio depende apenas de `shared/jobs.py` e `shared/events.py`, nunca da biblioteca concreta, para que a migração não afete os módulos.
3. **Critérios de migração monitoráveis:** as métricas de C1–C3 devem existir antes do fim do MVP (logs estruturados na F1; Prometheus no pós-MVP).
4. **Idempotência obrigatória** de todos os *handlers* e jobs, com testes.
