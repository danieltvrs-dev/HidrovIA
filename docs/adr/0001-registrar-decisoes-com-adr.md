# ADR-0001 — Registrar decisões arquiteturais com ADRs

- **Status:** Aceito
- **Data:** 2026-12-18
- **Histórico:** 2026-12-18 proposto → 2026-12-18 revisão técnica (recomendação: aceitar) → 2026-12-18 **aceito** pelo responsável pelo produto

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

## Revisão técnica (2026-12-18)

**Decisão recomendada:** aceitar sem alterações de mérito.

**Justificativa:** o projeto já depende de ADRs para registrar decisões aprovadas com condições (ADR-0004 e
ADR-0006). O formato é leve, versionado junto com o código e revisável em pull request.

**Alternativas consideradas:**

| Alternativa | Motivo para não adotar |
|-------------|------------------------|
| Decisões apenas em PRs e issues | Ficam espalhadas e difíceis de encontrar; dependem do GitHub |
| Wiki do GitHub | Fora do versionamento do repositório e da revisão por PR |
| Documento único de arquitetura | Mistura decisões de épocas diferentes e perde o histórico de cada uma |

**Consequências:** custo baixo de escrita; histórico rastreável; toda mudança de status passa por PR.

**Ajustes a incorporar se aceito:**

1. Incluir no texto o status **Aceito com ressalvas**, já usado no índice ([README](README.md)).
2. Registrar que **somente o responsável pelo produto muda o status** de um ADR, com data e referência à decisão.
3. Exigir que um ADR aceito só mude por um novo ADR que o substitua (já previsto no índice).

## Aceitação (2026-12-18)

Decisão aceita pelo responsável pelo produto. Os ajustes da revisão técnica passam a fazer parte da decisão:

1. Status válidos: **Proposto**, **Aceito**, **Aceito com ajustes** (ajustes da revisão incorporados à decisão),
   **Aceito com ressalvas** (aceito sob condições que precisam ser verificadas), **Rejeitado** e **Substituído**.
2. Somente o responsável pelo produto muda o status de um ADR; a mudança registra data e origem no campo **Histórico**.
3. Um ADR aceito não tem a decisão reescrita: mudanças de mérito exigem um novo ADR que o substitua.
   Correções de referência ou de redação são permitidas quando registradas no histórico.
