# 04 — Escopo do MVP

## 1. Definição

O MVP é a **menor versão que demonstra o ciclo completo de valor** sobre dados simulados:

> **dados chegam → são validados → anomalias viram suspeitas com evidência → um humano faz a triagem →
> incidente e OS são gerenciados → resultado de campo é registrado → indicadores refletem tudo isso.**

Se um item não contribui para esse ciclo, ele não está no MVP.

## 2. Dentro do escopo

| Módulo | Incluído no MVP |
|--------|-----------------|
| M10 Admin & Security | Login, JWT + refresh, RBAC com papéis fixos, isolamento por organização (app + RLS), chaves de API, auditoria |
| M1 Infrastructure | CRUD + importação GeoJSON/CSV de setores, reservatórios, trechos, hidrômetros, sensores |
| M2 Ingestion | API REST de lote com idempotência; upload CSV/Parquet assíncrono; registro de lotes |
| M3 Processing | Validação, unidades canônicas, deduplicação, lacunas, flags de qualidade, regras de falha de sensor, agregados horário/diário |
| M4 Detection | VMN por setor, balanço de massa, detector de ruptura; supressão por qualidade; agrupamento; avaliação contra ground truth |
| M5 Predictive | Score de risco heurístico e explicável por trecho/setor |
| M6 Geospatial | Mapa com camadas principais; setores coloridos por indicador; *vector tiles* para camadas grandes |
| M7 Incidents | Triagem de suspeitas, incidentes, OS, máquina de estados, prioridade, resultado de verificação, linha do tempo |
| M8 Automation | Regras de alerta simples, notificações in-app, supressão de repetidos |
| M9 Analytics | Balanço hídrico simplificado, KPIs de perdas e operacionais, painel de qualidade de dados, exportação CSV |
| Simulador | Cenários `small`, `vale-das-aguas` (principal) e `stress`; modos *backfill* e *live*; ground truth separado; histórico de ocorrências (F6) |
| Plataforma | Docker Compose, CI no GitHub Actions, OpenAPI, logs estruturados, health checks |

### "Should" que entram se houver capacidade (ordem de preferência)

1. Previsão de consumo por setor (XGBoost vs. baseline sazonal) — RF-PRD-01.
2. Detector multivariado não supervisionado (Isolation Forest) — RF-DET-04.
3. Notificações por e-mail (SMTP local em dev) — RF-AUT-03.
4. Detecção de hidrômetros com submedição/consumo zero — RF-DET-09.
5. Painel de desempenho de modelos — RF-ANL-05.

## 3. Fora do escopo do MVP

| Item | Motivo | Quando |
|------|--------|--------|
| Kafka | Volume do MVP é atendido por fila em PostgreSQL; contratos já são compatíveis com eventos | Quando houver ingestão contínua de alta frequência ou múltiplos consumidores independentes |
| Airflow | Poucos jobs agendados; um agendador simples no worker atende | Quando houver pipelines com dependências complexas e reprocessamentos frequentes |
| dbt | Camada analítica inicial é pequena; *views* materializadas atendem | Quando houver data warehouse / camada analítica separada |
| MLflow | Registro de modelos em tabela + artefatos versionados atende no início | Quando houver múltiplos modelos em re-treino recorrente |
| Prometheus/Grafana | Logs + health checks bastam no MVP | Fase de observabilidade |
| SSO/OIDC, MFA | Não necessários para demonstração | Antes de qualquer piloto real |
| App móvel de campo | Supervisor registra resultado na web | Pós-MVP |
| Modelagem hidráulica (EPANET/WNTR) | Alto custo; simulador estatístico atende | Avaliar pós-MVP |
| IA generativa | Sem finalidade operacional mensurável identificada | Somente se surgir caso de uso justificado |
| Provisionamento self-service de organizações (SaaS) | Organizações criadas por script/admin | Pós-MVP |
| Faturamento, controle de ativos físicos | Fora do posicionamento do produto | Nunca |

## 4. Critérios de aceite do MVP

1. `docker compose up` sobe todo o ambiente; um comando gera e carrega o cenário `small`, e outro carrega o cenário principal `vale-das-aguas`.
2. Os dados operacionais do simulador entram **exclusivamente pelos contratos públicos** (ingestão, importação de cadastro e de histórico), sem atalhos no banco. Apenas a criação da organização demo, do administrador e da chave de API usa o comando administrativo de desenvolvimento.
3. Leituras inválidas, duplicadas e lacunas aparecem no painel de qualidade de dados.
4. Para o cenário de avaliação padrão, um relatório de avaliação mostra recall, precisão e tempo até detecção por tipo de evento, por versão de detector.
5. Uma falha de sensor injetada **não** gera suspeita de vazamento com confiança alta (ou é rebaixada e sinalizada).
6. Uma operadora consegue: ver suspeita no mapa → abrir evidências → promover a incidente → supervisor cria OS → registra resultado → incidente fechado, com auditoria de cada passo.
7. Um usuário de uma organização não consegue acessar dados de outra (teste automatizado, inclusive com consultas diretas ao banco sob RLS).
8. KPIs de balanço hídrico por setor ficam a ± 5% dos parâmetros de perdas do simulador (CA-ANL-1).
11. Todos os critérios de aceite *Must* de [03-requisitos.md](03-requisitos.md#critérios-de-aceite-dos-requisitos-must) atendidos.
9. CI verde: lint, tipos, testes unitários e de integração, build do frontend.
10. Documentação (`/docs`, OpenAPI, cartões de modelo) atualizada.

## 5. Cenário de demonstração (roteiro)

1. Login como Operadora (organização demo do Vale das Águas — **dados simulados**).
2. Mapa do Vale das Águas (fundo neutro, sem ruas reais): Setor 07 destacado com severidade "alta" (cor e ícone).
3. Suspeita: "VMN +38% nos últimos 5 dias" — gráfico com referência e banda de confiança.
4. Ao lado, Setor 9 com alerta **rebaixado**: sensor de vazão travado — falha de sensor, não vazamento.
5. Promove Setor 07 a incidente; supervisor cria OS de pesquisa de vazamento.
6. Resultado registrado: "vazamento confirmado em trecho TRC-042". Indicadores e relatório de avaliação atualizados.
