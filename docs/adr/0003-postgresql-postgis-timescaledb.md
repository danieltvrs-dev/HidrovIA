# ADR-0003 — PostgreSQL + PostGIS + TimescaleDB como armazenamento principal

- **Status:** Proposto
- **Data:** 2026-12-18

## Contexto

O produto combina três naturezas de dados:

1. **Relacional/transacional:** usuários, incidentes, OS, cadastro.
2. **Geoespacial:** polígonos de setores, linhas de tubulação, pontos de ativos; consultas de proximidade e contenção.
3. **Séries temporais:** ~138 milhões de leituras/ano no perfil `full` do simulador, com agregações por hora/dia e janelas noturnas.

## Alternativas

| Opção | Prós | Contras |
|-------|------|---------|
| **A. PostgreSQL + PostGIS + TimescaleDB** | Um único banco; *joins* entre telemetria, cadastro e geometria; hypertables, compressão, agregados contínuos; SQL padrão | Imagem e versões precisam ser compatíveis; licença TSL do TimescaleDB para recursos avançados |
| B. PostgreSQL + PostGIS + banco de séries separado (InfluxDB, ClickHouse) | Desempenho analítico alto | Dois bancos, sincronização, sem *joins*, mais operação |
| C. PostgreSQL puro com particionamento nativo | Sem extensão extra | Reimplementar compressão, retenção e agregados contínuos manualmente |

## Decisão

**Opção A**, com TimescaleDB adotado **desde a Fase 3** (ingestão), pois o volume simulado já justifica
hypertables, compressão e agregados contínuos. PostGIS desde a Fase 2 (cadastro).

- Uso da imagem oficial que já inclui PostGIS e TimescaleDB (a confirmar na Fase 1: versão do PostgreSQL suportada por ambas as extensões).
- Recursos do TimescaleDB usados: hypertables, compressão, políticas de retenção, *continuous aggregates* — disponíveis na edição Community (licença TSL), que permite uso em produto SaaS próprio, mas **não** oferecer o TimescaleDB como serviço de banco. A verificação de licença está registrada como risco.

## Consequências

- Simplicidade operacional: um banco para backup, migração e observabilidade.
- Provedores gerenciados precisam suportar as duas extensões — restringe opções de hospedagem futura.
- Se o volume analítico crescer muito além do previsto, uma camada analítica (ClickHouse/warehouse + dbt) pode ser adicionada sem trocar o banco operacional.
