# HidrovIA — Documentação de Fundação

> **HidrovIA — by TAVS Systems**
> Plataforma de monitoramento, análise e prevenção de perdas em redes de distribuição de água.

Esta pasta contém a documentação da **Fase 0 (Fundação)**. Nenhum código foi escrito nesta fase.

**Situação (2026-12-18):** decisões Q1–Q7, A1–A4 e P1 registradas em
[10-riscos-dependencias.md §3](10-riscos-dependencias.md#3-decisões-do-responsável-pelo-produto-2026-12-18).
ADRs 0001, 0002, 0003, 0004, 0005, 0006 e 0010 aceitos (com ajustes ou ressalvas quando indicado); 0007, 0008,
0009 e 0011 continuam **Propostos**. O checklist de encerramento da Fase 0 e liberação da Fase 1 está em
[10-riscos-dependencias.md §5](10-riscos-dependencias.md#5-checklist-de-encerramento-da-fase-0-e-liberação-da-fase-1).

## Índice

| # | Documento | Conteúdo |
|---|-----------|----------|
| 01 | [Visão geral do produto](01-visao-geral.md) | Problema, proposta de valor, personas, princípios |
| 02 | [PRD v1](02-prd-v1.md) | Objetivos, métricas de sucesso, jornadas, módulos |
| 03 | [Requisitos](03-requisitos.md) | Requisitos funcionais (RF) e não funcionais (RNF) |
| 04 | [Escopo do MVP](04-escopo-mvp.md) | O que entra, o que fica fora, critérios de aceite |
| 05 | [Arquitetura C4](05-arquitetura-c4.md) | Diagramas de contexto e de containers |
| 06 | [Modelo de dados](06-modelo-de-dados.md) | Entidades, relacionamentos, estratégia de armazenamento |
| 07 | [Estrutura do repositório](07-estrutura-repositorio.md) | Organização de pastas e convenções |
| 08 | [Contratos de integração e eventos](08-contratos-integracao-eventos.md) | APIs de ingestão, envelope de eventos, catálogo |
| 09 | [Roadmap técnico](09-roadmap-tecnico.md) | Fases de desenvolvimento e entregáveis |
| 10 | [Riscos, dependências e decisões](10-riscos-dependencias.md) | Riscos, mitigação, decisões registradas, questões em aberto |
| 11 | [Glossário](11-glossario.md) | Termos do domínio de saneamento e do produto |
| 12 | [Plano da Fase 1](12-plano-fase-1.md) | Entregas, dependências e critérios de aceite da F1 (aprovado com ajustes, v1.1) |
| — | [ADRs](adr/README.md) | Registros de decisões arquiteturais |
| — | [Runbooks](runbooks/ambiente-local.md) | [Reprodução do ambiente local](runbooks/ambiente-local.md) e [versões fixadas](runbooks/versoes.md) |

## Convenções desta documentação

- Idioma da documentação e da interface: português (Brasil), com interface preparada para internacionalização. Código, API e identificadores: inglês.
- Diagramas em [Mermaid](https://mermaid.js.org/), renderizáveis no GitHub.
- Identificadores de requisitos: `RF-<módulo>-<nº>` e `RNF-<nº>`; prioridade MoSCoW (Must, Should, Could, Won't).
- **Dados simulados:** todo dado usado no desenvolvimento vem do simulador da
  *TAVS Water Distribution Network*, uma rede **fictícia** que abastece o **Vale das Águas**, município
  fictício inspirado no interior de Sergipe. Nenhum dado real de companhia de saneamento é usado e
  nenhuma rede real é reproduzida.
