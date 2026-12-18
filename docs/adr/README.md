# Architecture Decision Records (ADRs)

Formato: contexto → alternativas → decisão → consequências. Um ADR aceito não é editado;
se a decisão mudar, cria-se um novo ADR que o **substitui** (`Substituído por ADR-XXXX`).

Status possíveis: **Proposto** (pendente de revisão), **Aceito**, **Aceito com ressalvas** (aprovado sob
condições registradas no próprio ADR), **Rejeitado**, **Substituído**.

Somente o responsável pelo produto muda o status de um ADR. Nenhum ADR é aprovado, rejeitado ou
modificado sem registro da revisão no próprio documento.

| ADR | Título | Status |
|-----|--------|--------|
| [0001](0001-registrar-decisoes-com-adr.md) | Registrar decisões arquiteturais com ADRs | Proposto |
| [0002](0002-monolito-modular.md) | Monólito modular com API e worker | Proposto |
| [0003](0003-postgresql-postgis-timescaledb.md) | PostgreSQL + PostGIS + TimescaleDB como armazenamento principal | Proposto |
| [0004](0004-processamento-assincrono.md) | Processamento assíncrono com fila em PostgreSQL e outbox; Kafka adiado | **Aceito com ressalvas** (Q2, 2026-12-18) |
| [0005](0005-multitenancy-rls.md) | Multitenancy com schema compartilhado e Row-Level Security | Proposto |
| [0006](0006-autenticacao-rbac.md) | Autenticação própria com JWT, RBAC por permissões, OIDC futuro | **Aceito com ressalvas** (Q3, 2026-12-18) |
| [0007](0007-stack-frontend.md) | Stack do frontend: React, Vite, Tailwind, shadcn/ui, MapLibre, ECharts | Proposto |
| [0008](0008-estrategia-ia.md) | Estratégia de IA: baseline estatístico, avaliação temporal, humano no ciclo | Proposto |
| [0009](0009-dados-sinteticos-ground-truth.md) | Simulador como sistema externo e ground truth isolado | Proposto |
| [0010](0010-monorepo-ferramentas.md) | Monorepo e ferramentas de desenvolvimento | Proposto |
| [0011](0011-mapas-vector-tiles.md) | Mapas com vector tiles gerados pelo PostGIS | Proposto |
