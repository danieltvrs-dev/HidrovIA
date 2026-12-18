# 10 — Riscos, Dependências e Decisões

> Última revisão: 2026-12-18 — incorpora as decisões do responsável pelo produto sobre Q1–Q7.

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

## 4. Questões em aberto

| # | Questão | Contexto | Recomendação |
|---|---------|----------|--------------|
| A1 | **Escala do cenário diante do Vale das Águas** | Um município de ~60 mil habitantes tem da ordem de **18–22 mil ligações** (≈ 3 habitantes por ligação). Os parâmetros originais (100 mil hidrômetros, 50 setores, 20 reservatórios) correspondem a uma cidade de ~300 mil habitantes. | Criar o cenário realista `vale-das-aguas` (~20 mil hidrômetros, ~12 setores, ~5 reservatórios, sensores e trechos proporcionais) e manter os 100 mil hidrômetros como cenário `stress`, usado apenas para testes de carga e identificado como ampliado. **Pendente de decisão.** |
| A2 | **Posicionamento das coordenadas sintéticas** sobre o mapa-base | Se a rede fictícia for desenhada sobre uma área real do interior de Sergipe, o mapa-base mostrará ruas reais que não coincidem com a rede, e o local pode ser associado a um município real. | Posicionar a área sintética em região rural sem núcleo urbano real e limitar o zoom do mapa-base ao contexto regional; ou usar mapa-base neutro (sem ruas) no zoom de operação. **Pendente de decisão.** |
| A3 | **Licença do repositório público** | Sem licença, o código público fica com todos os direitos reservados por padrão; terceiros podem ver, mas não reutilizar. | Decidir antes do primeiro código relevante (F1). Opções: manter sem licença (portfólio, todos os direitos reservados), licença permissiva (MIT/Apache-2.0) ou copyleft (AGPL-3.0). |
| A4 | **ADRs pendentes de revisão** | ADR-0001, 0002, 0003, 0005, 0007, 0008, 0009, 0010 e 0011 continuam **Propostos**. | Revisar antes da F1; 0001, 0002, 0003, 0005 e 0010 são pré-requisitos da F1. |
| A5 | **Política de uso do mapa-base** | O provedor concreto (ADR-0011) depende de A2. | Definir junto com A2, na F4. |
