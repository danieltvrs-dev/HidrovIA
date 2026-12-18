# ADR-0009 — Simulador como sistema externo e ground truth isolado

- **Status:** Proposto
- **Data:** 2026-12-18

## Contexto

Todo o desenvolvimento usa dados da rede fictícia *TAVS Water Distribution Network*. Os dados precisam ser
reproduzíveis, representar cenários normais e anormais e permitir avaliar os detectores — sem que os
detectores "colem" a resposta.

## Alternativas

| Opção | Prós | Contras |
|-------|------|---------|
| **A. Simulador como pacote separado que usa apenas os contratos públicos** | Exercita ingestão e qualidade de verdade; troca por fonte real é transparente | *Backfill* de 12 meses mais lento que inserção direta |
| B. Seed direto no banco | Rápido | Não testa ingestão; mistura simulação com produto; risco de vazamento de rótulos |

## Decisão

**Opção A.**

- Pacote `simulator/` independente, configurado por cenários YAML, com **semente** fixa (reprodutível).
- Modos: *backfill* (arquivos Parquet enviados por `POST /ingestion/files`) e *live* (lotes via `POST /ingestion/readings`).
- Cadastro enviado por `POST /infrastructure/imports`.
- **Ground truth** (eventos injetados, início, fim, intensidade, ativo) gravado apenas nos arquivos do cenário. O backend **não possui tabela nem endpoint** para ele. Somente o pacote `ml/evaluation` o lê.
- Defeitos de dados (lacunas, duplicatas, travamentos) são injetados pelo simulador para exercitar o processamento.
- Organização demo marcada `is_simulated = true`; interface exibe "Dados simulados".

## Consequências

- Se o *backfill* via API se mostrar lento demais para o perfil `full`, otimizar o caminho de arquivos (COPY em lote no worker) — sem criar atalho fora do contrato.
- O simulador é estatístico; vazamentos não alteram a pressão segundo a física da rede. Limitação documentada; modelagem hidráulica (WNTR/EPANET) avaliada pós-MVP.
