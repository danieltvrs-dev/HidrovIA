# ADR-0001 — Registrar decisões arquiteturais com ADRs

- **Status:** Proposto
- **Data:** 2026-12-18

## Contexto

O HidrovIA será construído em etapas, com decisões que afetam vários módulos. Sem registro, o motivo
de cada escolha se perde e decisões são reabertas sem necessidade.

## Decisão

Registrar decisões arquiteturais relevantes como ADRs em `docs/adr/`, numerados sequencialmente,
em Markdown, no formato contexto → alternativas → decisão → consequências.

É relevante a decisão que: introduz ou remove tecnologia; muda fronteira entre módulos; altera contratos
públicos; afeta segurança, dados ou custo operacional.

## Consequências

- Revisões ficam explícitas; ADRs propostos são aprovados pelo responsável do produto antes da implementação.
- Pequeno custo de escrita por decisão.
