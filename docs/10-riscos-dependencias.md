# 10 — Riscos, Dependências e Decisões

> Última revisão: 2026-12-18 — incorpora as decisões Q1–Q7, A1–A4 e P1, a aceitação dos ADRs 0001, 0002,
> 0003, 0005 e 0010 e o checklist de liberação da Fase 1. Atualização de 2026-12-18: configurações do GitHub
> G1, G3, G4 e G5 concluídas e verificadas; G2 pendente até a E4.

## 1. Riscos

Probabilidade (P) e Impacto (I): A = alto, M = médio, B = baixo.

| # | Risco | P | I | Mitigação |
|---|-------|:-:|:-:|-----------|
| R1 | **Métricas otimistas por dados sintéticos:** os detectores podem aprender as regras do simulador e parecer melhores do que seriam em uma rede real | A | A | Comparar sempre com um baseline de domínio antes de adotar ML; manter o ground truth fora do backend; injetar ruído e defeitos de dados realistas; incluir eventos difíceis nos cenários de avaliação (vazamentos pequenos, vazamentos simultâneos a falhas de sensor); registrar a limitação em cada cartão de modelo |
| R2 | **Escopo excessivo:** 10 módulos e muitas tecnologias para uma equipe pequena | A | A | Limitar o MVP ao ciclo de valor completo; classificar requisitos por MoSCoW; introduzir cada tecnologia somente quando o gatilho registrado no ADR correspondente ocorrer |
| R3 | **Volume de dados** do perfil `full` excessivo para a máquina local e para o CI | M | M | Usar o perfil `small` em desenvolvimento e no CI; habilitar compressão e agregados contínuos no TimescaleDB; medir a ingestão por benchmark na F3 antes de usar o perfil `full` |
| R4 | **Vazamento de dados entre organizações** | B | A | Aplicar isolamento em duas camadas (filtro na aplicação e RLS no banco); conectar a aplicação com papel sem `BYPASSRLS`; manter testes automatizados de isolamento em todos os endpoints de listagem e detalhe |
| R5 | **Excesso de falsos positivos**, que reduz a confiança das equipes no produto | A | A | Rebaixar suspeitas quando os sensores envolvidos têm qualidade ruim; agrupar detecções repetidas; exibir confiança e evidências; usar a linguagem de "suspeita"; recalibrar limiares com os resultados de verificação em campo |
| R6 | **Incompatibilidade de versões** entre PostgreSQL, PostGIS, TimescaleDB e bibliotecas Python | M | M | Validar a imagem e as versões na F1; fixar versões em lockfiles e na imagem; executar os testes de integração com a mesma imagem usada no ambiente local |
| R7 | **Restrições da licença TSL do TimescaleDB** para certos usos comerciais e provedores gerenciados | M | M | Usar apenas recursos da edição Community; revisar a licença antes de qualquer oferta comercial; manter como alternativa o particionamento nativo do PostgreSQL com agregações próprias |
| R8 | **Carga excessiva no banco** por fila de jobs e outbox no mesmo PostgreSQL | M | M | Limpar periodicamente jobs concluídos e eventos publicados; criar índices adequados; monitorar o tamanho das tabelas e a latência da fila; migrar para broker dedicado quando os critérios do [ADR-0004](adr/0004-processamento-assincrono.md) forem atingidos |
| R9 | **Simulador pouco realista**, por ser estatístico e não resolver a física da rede | M | M | Calibrar perfis de consumo e perdas com referências públicas; documentar as simplificações; avaliar modelagem hidráulica (WNTR/EPANET) no pós-MVP |
| R10 | **Dependência de mapa-base externo** (disponibilidade e termos de uso) | M | B | Usar provedor público sem token, respeitando termos de uso e atribuição; manter como alternativa tiles próprios em PMTiles |
| R11 | **Divergência de contratos** entre backend, simulador e frontend | M | M | Manter `contracts/` como fonte única da verdade; executar testes de contrato no CI; gerar o cliente TypeScript a partir do OpenAPI |
| R12 | **Interpretação equivocada de "confirmado"**, atribuindo à IA uma confirmação que só o campo pode dar | B | A | Modelar estados explícitos; permitir confirmação apenas por `verification_outcome` registrado por uma pessoa; revisar os textos da interface |
| R13 | **Confusão entre a rede fictícia e uma rede real** (de Sergipe ou de qualquer companhia) | B | M | Identificar dados como simulados em todas as telas; marcar a organização como `is_simulated`; usar nomes, coordenadas e infraestrutura inteiramente sintéticos para o Vale das Águas; não reproduzir nenhuma rede real |
| **R14** | **Falta de representatividade dos dados sintéticos:** os cenários simulados podem não cobrir a variedade de comportamentos de redes reais (perfis de consumo, sazonalidade regional, intermitência de abastecimento, tipos de falha) | A | A | Criar cenários adversos (intermitência, sazonalidade forte, eventos sobrepostos, sensores degradados, cadastro inconsistente); avaliar a generalização treinando em um cenário e testando em outro com parâmetros diferentes; documentar nos cartões de modelo os limites de validade de cada modelo |
| **R15** | **Falta de rastreabilidade das decisões da IA:** não ser possível explicar, depois do fato, por que uma suspeita foi gerada, priorizada ou descartada | M | A | Registrar em cada saída: evidências, modelo e versão, janela e fontes de dados utilizadas, pontuação de risco e fatores; registrar o histórico de decisões humanas (triagem, promoção, descarte com motivo, resultado de campo) na auditoria e na linha do tempo do incidente |

> R1 e R14 são complementares: R1 trata do **otimismo das métricas** dentro do simulador;
> R14 trata da **cobertura dos cenários** em relação ao mundo real.

## 2. Dependências

### Dependências entre módulos (ordem de construção)

```mermaid
flowchart LR
    M10[M10 IAM] --> M1[M1 Infra]
    M1 --> M2[M2 Ingestion]
    M2 --> M3[M3 Processing]
    M3 --> M4[M4 Detection]
    M3 --> M5[M5 Predictive]
    M1 --> M6[M6 Geo]
    M4 --> M7[M7 Incidents]
    M7 --> M8[M8 Automation]
    M4 --> M8
    M3 --> M9[M9 Analytics]
    M7 --> M9
    SIM[Simulador] --> M2
    SIM -. ground truth .-> EVAL[Avaliação ML]
    M4 --> EVAL
```

### Dependências externas

| Dependência | Uso | Risco associado |
|-------------|-----|-----------------|
| PostgreSQL + PostGIS + TimescaleDB | Armazenamento principal | R6, R7 |
| Imagem Docker com as extensões | Ambiente local e CI | R6 |
| MinIO / S3 | Arquivos e artefatos | Baixo |
| Mapa-base cartográfico público | Contexto geográfico do mapa | R10, R13 |
| Mailpit (dev) / SMTP | E-mail | Baixo |
| GitHub — repositório público `HidrovIA` e Actions | Código e CI | Repositório público: varredura de segredos obrigatória (RNF-05) |
| Bibliotecas Python (FastAPI, SQLAlchemy, scikit-learn, XGBoost...) | Backend e ML | R6 |

## 3. Decisões do responsável pelo produto (2026-12-18)

| # | Tema | Decisão | Onde está registrada |
|---|------|---------|---------------------|
| Q1 | Região geográfica | **Aprovada com ajustes.** Ambiente fictício **Vale das Águas**, município fictício de ~60 mil habitantes inspirado no interior de Sergipe, com geografia urbana e rural. Coordenadas, setores, bairros, reservatórios, tubulações e consumidores inteiramente sintéticos. Mapa-base cartográfico público quando aplicável, respeitando termos de uso e atribuição. Nenhuma rede real reproduzida. Toda a interface identifica dados operacionais como simulados. | [PRD §7](02-prd-v1.md#7-simulador-e-dados-sintéticos), [Visão §8](01-visao-geral.md#8-cenário-de-demonstração) |
| Q2 | Fila assíncrona | **Aprovada com ressalvas.** Fila no PostgreSQL para o MVP, com critérios documentados para migração futura para broker dedicado. | [ADR-0004](adr/0004-processamento-assincrono.md) |
| Q3 | Autenticação | **Aprovada com ressalvas.** Autenticação própria no MVP com bibliotecas consolidadas, JWT, Argon2id e RBAC. Nenhum mecanismo criptográfico próprio. | [ADR-0006](adr/0006-autenticacao-rbac.md) |
| Q4 | Idioma | **Aprovada.** Interface em pt-BR; código e API em inglês; textos preparados para internacionalização. | [RNF-52](03-requisitos.md#usabilidade-e-acessibilidade), [README](README.md) |
| Q5 | Repositório | **Registrada.** Repositório **público** `HidrovIA` no GitHub, com README inicial e `.gitignore` do template Python. **Licença ainda não definida.** | [Estrutura do repositório](07-estrutura-repositorio.md#repositório-remoto), [Roadmap F1](09-roadmap-tecnico.md#f1--esqueleto-do-repositório-e-plataforma) |
| Q6 | Hospedagem | **Aprovada.** Desenvolvimento local inicialmente; hospedagem demonstrativa avaliada após a conclusão do MVP. | [C4 §5](05-arquitetura-c4.md#5-ambientes), [Roadmap](09-roadmap-tecnico.md) |
| Q7 | Unidades | **Aprovada.** L/s (vazão), mca (pressão) e m³ (volume), com padronização interna, identificação explícita da unidade em cada leitura e conversões controladas. | [Modelo de dados §1](06-modelo-de-dados.md#1-convenções), [Contratos](08-contratos-integracao-eventos.md), RNF-26 |
| A1 | Escala do cenário | **Decidida.** Cenário principal `vale-das-aguas` com ~20 mil hidrômetros, 12 setores e 5 reservatórios; cenário `stress` com até 100 mil hidrômetros. | [PRD §7.2](02-prd-v1.md#72-cenários-de-simulação-decisão-a1-2026-12-18), [Modelo de dados §5](06-modelo-de-dados.md#5-estimativa-de-volume-12-meses) |
| P1 | Dimensionamento de sensores e trechos | **Decidida — dimensionamento alternativo.** Cenário principal com ~120 sensores e ~120 trechos de tubulação (~10 de cada por setor), em vez do proporcional (~100 e ~60). | [PRD §7.2](02-prd-v1.md#72-cenários-de-simulação-decisão-a1-2026-12-18) |
| A2 | Coordenadas e mapa | **Decidida.** Coordenadas e infraestrutura geográfica inteiramente sintéticas, sem associação com ruas, redes ou infraestrutura de municípios reais; fundo neutro no zoom operacional; mapa-base público apenas para contexto regional. | [PRD §7.1.2](02-prd-v1.md#712-representação-geográfica-decisão-a2-2026-12-18), RF-GEO-06 |
| A3 | Licença | **Decidida.** Repositório sem licença definida por enquanto; todos os direitos reservados até decisão futura. | [Estrutura do repositório](07-estrutura-repositorio.md#repositório-remoto), [README](../README.md#licença) |
| A4 | ADRs da fundação | **Decidida.** ADR-0001 aceito; ADR-0002, 0005 e 0010 aceitos com ajustes; ADR-0003 aceito com ressalvas (prova de conceito na F1). | [Índice de ADRs](adr/README.md) |

## 4. Pendências

### 4.1 Configuração do GitHub (responsável pelo repositório)

| # | Pendência | Situação | Evidência e referência |
|---|-----------|----------|------------------------|
| G1 | Criar o ruleset `main-protection` (PR obrigatório, bloqueio de force push, restrição de exclusão, 0 aprovações enquanto houver um único desenvolvedor) | ✅ Concluída (2026-12-18) | Ruleset ID `29905765`, ativo, verificado pela API — [07 — Estado verificado](07-estrutura-repositorio.md#estado-verificado-em-2026-12-18-após-a-configuração) |
| G2 | Exigir a verificação `ci-gate` no ruleset — **somente depois** que o CI existir (F1) | ⏳ Pendente — depende da E4 | [ADR-0010](adr/0010-monorepo-ferramentas.md); [plano da F1, E4](12-plano-fase-1.md#e4--integração-contínua-e-segurança-do-repositório) |
| G3 | Ativar alertas e atualizações de segurança do Dependabot | ✅ Concluída (2026-12-18) | Alertas ativos; *security updates* ativos e não pausados. `.github/dependabot.yml` será criado na E1 (Python/uv), E4 (GitHub Actions) e E9 (npm/pnpm, se aprovado) |
| G4 | Ativar exclusão automática de branches após merge e *private vulnerability reporting* | ✅ Concluída (2026-12-18) | Ambos ativos; *secret scanning* e *push protection* já estavam ativos; CodeQL reavaliado na E3 ou E4 |
| G5 | Ativar privacidade de e-mail na conta do GitHub | ✅ Concluída | Configurada pelo responsável; commits com endereço *noreply* do GitHub |

Ponto de atenção: o parâmetro `require_extra_approval_for_unattributed_changes`, incluído automaticamente
pelo GitHub no ruleset, permanece inalterado e ainda não foi testado na prática
([07 — Pontos de atenção](07-estrutura-repositorio.md#pontos-de-atenção)).

### 4.2 ADRs e decisões ainda pendentes

| # | Pendência | Quando |
|---|-----------|--------|
| P2 | **ADR-0007 (frontend)** — avaliação necessária se o frontend entrar no escopo da F1 (entrega F1-B do [plano](12-plano-fase-1.md)) | Antes da F1-B |
| P3 | ADR-0009 (simulador e ground truth) | Antes da F2 |
| P4 | ADR-0011 (mapas) e mapa-base regional (A5: critérios técnicos, custo, atribuição e termos de uso) | Antes da F4 |
| P5 | ADR-0008 (IA) — referência a `platform.model_version` já corrigida | Antes da F5 |
| P6 | Área sintética do Vale das Águas (*bounding box*) verificada sem núcleo urbano real | F2 |

## 5. Checklist de encerramento da Fase 0 e liberação da Fase 1

### 5.1 Encerramento da Fase 0

| # | Item | Situação |
|---|------|----------|
| 1 | Documentação de fundação integrada à `main` | ✅ PR #1 |
| 2 | Decisões Q1–Q7, A1–A4 e P1 registradas | ✅ |
| 3 | ADRs da fundação avaliados: 0001, 0002, 0003, 0005, 0010 (além de 0004 e 0006) | ✅ |
| 4 | Ajustes e ressalvas dos ADRs incorporados ao texto, com histórico | ✅ |
| 5 | Critérios de aceite para todos os requisitos *Must* | ✅ [03](03-requisitos.md#critérios-de-aceite-dos-requisitos-must) |
| 6 | Referência do ADR-0008 corrigida | ✅ |
| 7 | Revisão da documentação da Fase 0 integrada à `main` por PR | ✅ PR #2 |
| 8 | Configurações do GitHub G1, G3, G4 e G5 | ✅ Concluídas e verificadas (2026-12-18) — ver [§4.1](#41-configuração-do-github-responsável-pelo-repositório) |
| 9 | Exigência do `ci-gate` no ruleset (G2) | ⏳ Pendente até a E4 — **não bloqueia** o encerramento da Fase 0 nem o início da F1; é concluída dentro da F1 |

### 5.2 Liberação da Fase 1

| # | Item | Situação | Bloqueia |
|---|------|----------|----------|
| 1 | Itens 7 e 8 do encerramento da Fase 0 | ✅ | — |
| 2 | [Plano detalhado da Fase 1](12-plano-fase-1.md) aprovado | ✅ Aprovado com ajustes (v1.1, 2026-12-18); critério de reprodução corrigido na v1.2 | — |
| 2a | Autorização expressa para iniciar a E1 | ✅ Concedida (2026-12-18), somente para a E1 | — |
| 3 | ADR-0007 avaliado | ⏳ Aguardando | Apenas a entrega F1-B (frontend) |
| 4 | Pendências P3–P6 | Não bloqueiam a F1 | Fases F2–F5 |
| 5 | G2 — exigir `ci-gate` no ruleset | ⏳ Concluída durante a E4 | Não bloqueia o início da F1; bloqueia o encerramento da F1 (critério M5 do plano) |
