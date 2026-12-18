# ADR-0003 — PostgreSQL + PostGIS + TimescaleDB como armazenamento principal

- **Status:** Aceito com ressalvas
- **Data:** 2026-12-18
- **Histórico:** 2026-12-18 proposto → 2026-12-18 revisão técnica (recomendação: aceitar com ressalvas) → 2026-12-18 **aceito com ressalvas** pelo responsável pelo produto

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

## Revisão técnica (2026-12-18)

**Decisão recomendada:** aceitar com ressalvas — PostgreSQL + PostGIS desde a F1; TimescaleDB mantido,
condicionado a uma prova de conceito na F1 e com uso restrito a recursos substituíveis.

**Justificativa:** um único banco atende dados transacionais, geográficos e séries temporais, com consultas
que cruzam os três (ex.: vazão noturna por setor dentro de um polígono). PostGIS é padrão de mercado e sem
restrição de licença. O TimescaleDB reduz trabalho com particionamento, compressão e agregados contínuos.

**Mudança de contexto desde a proposta:** com a decisão A1, o cenário principal tem **~28 milhões** de
leituras/ano (antes ~138 milhões). Esse volume ainda se beneficia do TimescaleDB, mas também seria atendido
por particionamento nativo. O TimescaleDB passa a ser uma **conveniência forte**, não uma necessidade — o
que justifica limitar a dependência dele.

**Alternativas:**

| Alternativa | Avaliação |
|-------------|-----------|
| PostgreSQL puro com particionamento nativo + *views* materializadas | Viável para o cenário principal; mais código próprio para compressão, retenção e atualização incremental. **Plano B** |
| Banco de séries separado (InfluxDB, ClickHouse) | Rejeitado: dois bancos, sem *joins* com cadastro e geometria |

**Consequências e riscos:**

1. **Licença (R7):** compressão e agregados contínuos pertencem à edição Community (licença TSL). O uso em um
   produto SaaS próprio é permitido, mas provedores de PostgreSQL gerenciado costumam não oferecer esses
   recursos. Hospedagem futura fica limitada a banco autogerenciado ou a provedores que suportem a edição
   Community. A verificação jurídica da licença é pré-requisito de qualquer oferta comercial.
2. **Compatibilidade com RLS (ADR-0005):** a documentação do TimescaleDB indica limitações de RLS em agregados
   contínuos. Se confirmado, os agregados serão acessados por *views* com filtro de organização (`security_barrier`)
   ou por funções, nunca diretamente.
3. **Restrições de hypertable:** chaves únicas precisam incluir a coluna de tempo — compatível com a chave
   natural `(organization_id, device_id, ts)` do modelo de dados.

**Ressalvas propostas para aceite:**

1. **Prova de conceito na F1**, com resultado registrado: imagem Docker com PostgreSQL + PostGIS + TimescaleDB
   e versões fixadas; RLS em hypertable comprimida; RLS (ou alternativa) em agregado contínuo; desempenho de
   ingestão com o cenário `small`.
2. **Uso restrito:** hypertables, compressão, retenção, agregados contínuos e `time_bucket`. Nenhum outro recurso
   específico sem novo ADR, para manter o plano B viável.
3. Se a prova de conceito falhar em algum item crítico, o plano B é adotado por novo ADR antes da F3.

## Aceitação (2026-12-18)

Decisão aceita pelo responsável pelo produto **sob as ressalvas 1–3 da revisão técnica**, que permanecem
condições a verificar:

1. **Prova de conceito na F1**, com resultado registrado neste ADR: imagem com PostgreSQL + PostGIS + TimescaleDB e
   versões fixadas; RLS em hypertable comprimida; RLS (ou alternativa por *views*/funções) em agregado contínuo;
   ingestão com o cenário `small`.
2. **Uso restrito** a hypertables, compressão, retenção, agregados contínuos e `time_bucket`; qualquer outro recurso
   específico do TimescaleDB exige novo ADR.
3. **Plano B:** se a prova de conceito falhar em item crítico, particionamento nativo do PostgreSQL é adotado por
   novo ADR antes da F3.

Revisão jurídica da licença TSL continua obrigatória antes de qualquer oferta comercial (risco R7).
