# 09 — Roadmap Técnico

Fases incrementais. Cada fase termina com: CI verde, documentação atualizada, demonstração do que foi
entregue e revisão antes da próxima. Não há datas: a duração depende da capacidade da equipe.

```mermaid
flowchart LR
    F0[F0 Fundação] --> F1[F1 Esqueleto<br/>e plataforma]
    F1 --> F2[F2 Cadastro e<br/>simulador]
    F2 --> F3[F3 Ingestão e<br/>qualidade]
    F3 --> F4[F4 Frontend<br/>e mapa]
    F3 --> F5[F5 Detecção]
    F4 --> F6[F6 Incidentes<br/>e OS]
    F5 --> F6
    F6 --> F7[F7 Automação e<br/>analytics]
    F7 --> F8[F8 Predição e<br/>hardening — MVP]
    F8 --> P[Pós-MVP]
```

## F0 — Fundação *(esta entrega)*

- Documentação de produto, requisitos, arquitetura, dados, contratos, ADRs, roadmap.
- **Situação (2026-12-18):** decisões Q1–Q7, A1–A4 e P1 registradas; ADRs da fundação aceitos; encerramento depende dos itens pendentes do [checklist](10-riscos-dependencias.md#51-encerramento-da-fase-0).
- **Saída:** decisões revisadas; ADRs passam de *Proposto* para *Aceito* ou são ajustados.

## F1 — Esqueleto do repositório e plataforma

**Plano detalhado:** [12-plano-fase-1.md](12-plano-fase-1.md) (aprovado com ajustes, v1.2; E1 autorizada em 2026-12-18, demais entregas não autorizadas). **Pré-requisitos:** [checklist de liberação](10-riscos-dependencias.md#52-liberação-da-fase-1).

- ~~Conectar a pasta local ao repositório público `HidrovIA` no GitHub~~ — feito em 2026-12-18; `.gitignore` complementado e README reescrito (PR #1).
- Monorepo, `.env.example`, `.gitattributes` (fins de linha), `.editorconfig`, Makefile.
- Docker Compose: PostgreSQL (PostGIS + TimescaleDB), API, worker, web. MinIO entra na F3 e Mailpit na F7, quando forem necessários.
- Comando administrativo de desenvolvimento para criar a organização demo (`is_simulated = true`), o administrador e a chave de API do simulador.
- Backend: FastAPI com `shared/` (config, banco, logging, erros, health checks), Alembic, estrutura de módulos e `import-linter`.
- Prova de conceito da fila em PostgreSQL + outbox (ADR-0004).
- **M10 base:** organizações, usuários, login JWT/refresh, RBAC por permissões, RLS, auditoria, chaves de API.
- Frontend: Vite + React + TS + Tailwind + shadcn/ui, tema HidrovIA, layout autenticado, tela de login.
- GitHub Actions: lint, tipos, testes (com PostgreSQL em container), build, varredura de segredos.
- **Pronto quando:** `make up` sobe tudo; login funciona; teste de isolamento entre organizações passa.

## F2 — Cadastro de infraestrutura e simulador (rede)

- M1: entidades georreferenciadas, CRUD, importação GeoJSON com relatório de erros.
- Simulador: geração da rede sintética do **Vale das Águas** (setores, bairros, reservatórios, trechos, hidrômetros, sensores), cenários conforme a decisão A1, semente.
- Simulador envia cadastro pela API de importação.
- Definição e verificação da área sintética do Vale das Águas (sem núcleo urbano real, decisão A2).
- **Pronto quando:** cenários `small` e `vale-das-aguas` carregados via API; consultas espaciais básicas testadas.

## F3 — Ingestão e processamento de dados

- M2: `POST /ingestion/readings`, `POST /ingestion/files`, status de lote, idempotência.
- M3: validação, unidades canônicas, deduplicação, lacunas, flags de qualidade, regras de falha de sensor, hypertables, compressão, agregados contínuos.
- Simulador: séries temporais (consumo, vazão, pressão, nível), defeitos de dados e eventos anômalos; modos *backfill* e *live*; ground truth separado.
- **Pronto quando:** 2 meses do cenário `small` ingeridos; defeitos injetados aparecem como problemas de qualidade; benchmark de ingestão registrado.

## F4 — Frontend operacional e mapa

- M6: endpoint de *vector tiles*, camadas, setores coloridos por indicador; escolha do mapa-base regional pelos critérios de A5 e fundo neutro no zoom operacional (A2).
- Telas: mapa, detalhe de setor e ativo com gráficos de séries, painel de qualidade de dados, cadastro.
- Design system: tokens, cores de severidade acessíveis, componentes base, selo "Dados simulados".
- **Pronto quando:** cenário `vale-das-aguas` navegável no mapa e RNF-13 atendido no cenário `stress` (100 mil hidrômetros).

## F5 — Detecção (AI Detection Engine v1)

- Detectores de VMN, balanço de massa e ruptura; supressão por qualidade de dados; agrupamento em suspeitas.
- `ml/evaluation`: relatório de avaliação contra ground truth (recall, precisão, tempo até detecção) por versão.
- Cartões de modelo em `docs/models/`.
- **Pronto quando:** relatório de avaliação reproduzível; falha de sensor injetada não vira suspeita de vazamento de alta confiança.

## F6 — Gestão de incidentes e ordens de serviço

- M7: triagem de suspeitas, incidentes, máquina de estados, prioridade explicável, OS, resultado de verificação, linha do tempo.
- Telas: fila de suspeitas, detalhe com evidências, incidentes, OS.
- **Pronto quando:** ciclo completo da [jornada de demonstração](04-escopo-mvp.md#5-cenário-de-demonstração-roteiro) executável com auditoria.

## F7 — Automação e analytics

- M8: regras de alerta, notificações in-app (e-mail se houver capacidade), supressão de repetidos.
- M9: balanço hídrico simplificado, KPIs de perdas e operacionais, exportação CSV.
- M5 (parte 1): score de risco heurístico e explicável.
- **Pronto quando:** painel gerencial reflete os incidentes e o balanço hídrico confere com o simulador dentro da tolerância.

## F8 — Predição, hardening e fechamento do MVP

- M5 (parte 2, *Should*): previsão de consumo por setor (XGBoost vs. baseline), backtesting.
- Isolation Forest (*Should*), se houver capacidade.
- Avaliação de generalização em cenários adversos (R14).
- Testes de carga da ingestão e das APIs de painel; revisão de segurança; backup/restore documentado e testado.
- Roteiro de demonstração e documentação final.
- **Pronto quando:** todos os [critérios de aceite do MVP](04-escopo-mvp.md#4-critérios-de-aceite-do-mvp) atendidos.

## Pós-MVP (ordem a definir conforme necessidade)

| Item | Gatilho |
|------|---------|
| Hospedagem demonstrativa | Avaliada após a conclusão do MVP (decisão Q6) |
| Prometheus + Grafana | Primeiro ambiente compartilhado/hospedado |
| Classificador supervisionado (XGBoost) de ocorrências | Volume suficiente de resultados de verificação |
| MLflow | Re-treinos recorrentes de vários modelos |
| Kafka | Gatilhos do ADR-0004 |
| Airflow | Pipelines com dependências e reprocessamentos complexos |
| dbt + camada analítica | Necessidade de warehouse/relatórios pesados |
| SSO/OIDC, MFA | Antes de qualquer piloto com dados reais |
| App de campo (PWA/mobile) | Uso por técnicos em campo |
| Modelagem hidráulica (WNTR/EPANET) | Necessidade de simulação física mais realista |
| Provisionamento SaaS self-service, cobrança | Estratégia comercial definida |
