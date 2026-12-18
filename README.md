# HidrovIA

**A rota inteligente para redes de distribuição sem perdas.**

*by TAVS Systems*

---

> **Situação atual:** Fase 0 (fundação documental) encerrada; **Fase 1 em andamento**, começando pela
> fundação do repositório (E1). **Ainda não há funcionalidades implementadas**; as funcionalidades descritas
> abaixo são o escopo planejado, não recursos prontos.

## Visão geral

O HidrovIA é uma plataforma inteligente para monitoramento, análise e prevenção de perdas em redes de
distribuição de água. Ela combina engenharia de dados, análise geoespacial, inteligência artificial e
automação para indicar **onde** provavelmente há um problema na rede, **quão grave** ele é e **o que
fazer primeiro**.

A plataforma é pensada para companhias de saneamento, concessionárias e gestores de infraestrutura
hídrica, com arquitetura preparada para evoluir para uma solução SaaS.

## O problema

Redes de distribuição perdem uma parcela relevante da água produzida, por:

- vazamentos não visíveis e rupturas em tubulações;
- falhas em hidrômetros e sensores, que geram dados errados e alarmes falsos;
- variações anormais de pressão e vazão percebidas tarde demais;
- sistemas operacionais isolados, sem visão integrada;
- dificuldade de transformar grandes volumes de dados em decisões priorizadas.

## Funcionalidades planejadas

| Área | O que o HidrovIA fará |
|------|-----------------------|
| Gestão da infraestrutura | Cadastro georreferenciado de setores, reservatórios, tubulações, hidrômetros e sensores |
| Ingestão de dados | Recebimento de leituras por API e arquivos, com idempotência e rastreio de lotes |
| Qualidade de dados | Validação, padronização de unidades, deduplicação, detecção de lacunas e de falhas de sensores |
| Detecção de anomalias | Vazão mínima noturna, balanço de massa por setor, detecção de rupturas e modelos de machine learning |
| Inteligência preditiva | Previsão de consumo e pontuação de risco de ativos e setores |
| Inteligência geoespacial | Mapa da rede com camadas operacionais e indicadores por setor |
| Gestão de ocorrências | Triagem de suspeitas, incidentes, ordens de serviço e registro do resultado em campo |
| Automação | Regras de alerta e notificações, sem acionar intervenções físicas |
| Indicadores e relatórios | Balanço hídrico, índice de perdas, tempos de atendimento e custos |
| Administração e segurança | Usuários, papéis (RBAC), isolamento entre organizações e auditoria |

**Princípio central:** a IA aponta **suspeitas**, com evidências e nível de confiança. Um vazamento só é
considerado confirmado após verificação em campo registrada por uma pessoa.

## Arquitetura e tecnologias (propostas)

Monólito modular com processamento assíncrono, organizado em dez módulos de domínio.
As decisões estão registradas como ADRs e parte delas ainda está em revisão.

| Camada | Tecnologias |
|--------|-------------|
| Backend | Python, FastAPI, Pydantic, SQLAlchemy, Alembic, Pytest |
| Frontend | React, TypeScript, Vite, Tailwind CSS, shadcn/ui, MapLibre GL JS, Apache ECharts |
| Banco de dados | PostgreSQL, PostGIS, TimescaleDB |
| Processamento | Fila de jobs em PostgreSQL com outbox transacional; broker dedicado (ex.: Kafka) quando justificado |
| IA e dados | pandas, NumPy, scikit-learn, XGBoost |
| Infraestrutura | Docker, Docker Compose, GitHub Actions |

Detalhes em [docs/05-arquitetura-c4.md](docs/05-arquitetura-c4.md) e [docs/adr/](docs/adr/README.md).

## Instalação e execução

Por enquanto, só o ambiente de **ferramentas de desenvolvimento** do backend (Python 3.13, uv, Ruff, mypy,
pytest) pode ser reproduzido: veja [docs/runbooks/ambiente-local.md](docs/runbooks/ambiente-local.md).
Banco de dados, API, worker e Docker Compose entram nas próximas entregas da
[Fase 1](docs/12-plano-fase-1.md); esta seção será atualizada quando estiverem implementados e validados.

## Estrutura do projeto

Estrutura atual:

```text
HidrovIA/
├── .github/            # Configuração do Dependabot
├── backend/            # Projeto Python (por enquanto, só ferramentas de desenvolvimento e uv.lock)
├── docs/               # Documentação de produto, arquitetura, decisões (ADRs) e runbooks
├── .editorconfig
├── .env.example        # Modelo de variáveis de ambiente, sem segredos
├── .gitattributes
├── .gitignore
├── .python-version
├── Makefile            # Atalhos de desenvolvimento
└── README.md
```

A estrutura planejada do monorepo (backend, frontend, simulador, ML, contratos e infraestrutura) está
descrita em [docs/07-estrutura-repositorio.md](docs/07-estrutura-repositorio.md).

## Documentação

| Documento | Conteúdo |
|-----------|----------|
| [Visão geral](docs/01-visao-geral.md) | Problema, proposta de valor, personas e princípios |
| [PRD v1](docs/02-prd-v1.md) | Objetivos, métricas, jornadas, módulos e abordagem de IA |
| [Requisitos](docs/03-requisitos.md) | Requisitos funcionais e não funcionais |
| [Escopo do MVP](docs/04-escopo-mvp.md) | O que entra no MVP e critérios de aceite |
| [Roadmap técnico](docs/09-roadmap-tecnico.md) | Fases de desenvolvimento |
| [Riscos e decisões](docs/10-riscos-dependencias.md) | Riscos, decisões registradas e questões em aberto |

Índice completo em [docs/README.md](docs/README.md).

## Situação do desenvolvimento

| Fase | Descrição | Situação |
|------|-----------|----------|
| F0 | Fundação: documentação, arquitetura e decisões | Concluída |
| F1 | Esqueleto do repositório e plataforma | Em andamento (E1 — fundação do repositório) |
| F2–F8 | Cadastro, ingestão, frontend, detecção, incidentes, automação, MVP | Não iniciadas |

## Aviso sobre dados sintéticos

Todos os dados usados no desenvolvimento e nas demonstrações são **sintéticos**. Eles são gerados por um
simulador para a **TAVS Water Distribution Network**, uma rede fictícia que abastece o **Vale das Águas**,
município fictício inspirado no interior de Sergipe, Brasil.

- Coordenadas, setores, bairros, reservatórios, tubulações e consumidores são inteiramente fictícios.
- Nenhuma rede real de abastecimento é reproduzida.
- Nenhum dado de companhia de saneamento ou de cliente real é utilizado.
- Métricas de modelos obtidas com dados sintéticos não representam o desempenho em redes reais.

## Licença

Licença ainda não definida. Até que seja definida, todos os direitos são reservados.

---

**HidrovIA** — *by TAVS Systems*
