# 02 — Product Requirements Document (PRD) v1

| Campo | Valor |
|-------|-------|
| Produto | HidrovIA — by TAVS Systems |
| Versão do documento | 1.2 (rascunho para revisão) |
| Data | 2026-12-18 |
| Status | Proposto — v1.1 incorpora Q1–Q7; v1.2 incorpora A1–A5 e a auditoria da Fase 0 |

## 1. Contexto

Ver [Visão geral](01-visao-geral.md). Este PRD define **o que** o produto deve fazer na sua primeira
versão demonstrável e **como mediremos** se funciona. Requisitos detalhados estão em
[03-requisitos.md](03-requisitos.md); o recorte do MVP está em [04-escopo-mvp.md](04-escopo-mvp.md).

## 2. Objetivos

| # | Objetivo | Como saberemos |
|---|----------|----------------|
| O1 | Detectar vazamentos simulados antes que se tornem rupturas | Recall e tempo até detecção medidos contra o *ground truth* do simulador |
| O2 | Distinguir falha de sensor de anomalia hidráulica | Taxa de falsos alarmes de vazamento causados por sensor defeituoso |
| O3 | Priorizar ocorrências por impacto | Correlação entre prioridade atribuída e volume perdido simulado |
| O4 | Fechar o ciclo suspeita → OS → resultado | 100% das suspeitas confirmadas/descartadas têm trilha auditável |
| O5 | Exibir indicadores de perdas confiáveis | Balanço hídrico por setor reproduz os parâmetros do simulador dentro de tolerância |
| O6 | Ser um produto demonstrável e bem arquitetado | Ambiente sobe com um comando; testes automatizados no CI; documentação atualizada |

### Não objetivos (v1)

- Controle de ativos da rede (válvulas, bombas) — fora de escopo permanente.
- Faturamento ou gestão comercial.
- Modelagem hidráulica completa (EPANET) — avaliada em fase futura.
- App móvel de campo.
- Integração com companhias reais.

## 3. Métricas de sucesso (avaliadas sobre dados simulados)

| Métrica | Definição | Meta inicial (a calibrar) |
|---------|-----------|---------------------------|
| Recall de vazamentos | % de vazamentos injetados detectados em até N dias | ≥ 80% para vazamentos acima de um limiar de vazão |
| Precisão de alertas | % de suspeitas de vazamento que correspondem a eventos injetados | ≥ 60% |
| Tempo médio até detecção | Início do vazamento injetado → primeira suspeita | Reportar por classe de severidade |
| Falsos alarmes por falha de sensor | Suspeitas de vazamento causadas por sensor com falha | < 10% das suspeitas |
| Erro de previsão de consumo | MAPE / WAPE por setor, horizonte de 7 dias | Melhor que *baseline* sazonal ingênuo |
| Latência de ingestão | Leitura recebida → disponível para consulta | p95 < 60 s (modo contínuo) |

> As metas são **hipóteses iniciais**. Resultados sobre dados sintéticos tendem a ser otimistas;
> a documentação de cada modelo deve registrar essa limitação (ver [Riscos](10-riscos-dependencias.md)).

## 4. Usuários e jornadas principais

### J1 — Monitoramento e triagem (Operadora do CCO)

1. Abre o painel operacional; vê o mapa da rede com setores coloridos por nível de risco.
2. Recebe um alerta: *"Suspeita de vazamento — Setor 07 — vazão mínima noturna +38% vs. referência"*.
3. Abre a suspeita: vê gráfico do sinal, janela de referência, modelo/versão e sensores envolvidos.
4. Verifica a qualidade dos dados (sensor saudável? leituras ausentes?).
5. Decide: **descartar** (com motivo), **manter em observação** ou **abrir incidente**.

### J2 — Gestão de incidente e OS (Supervisor de Campo)

1. Vê a fila de incidentes por prioridade.
2. Cria ordem de serviço (pesquisa de vazamento, reparo, troca de hidrômetro, manutenção de sensor).
3. Atribui equipe; acompanha status.
4. Registra o resultado: *vazamento confirmado / não encontrado / outra causa*, custo, tempo, volume estimado.
5. O resultado alimenta os rótulos para avaliação e re-treino dos modelos.

### J3 — Análise de perdas (Analista de Controle de Perdas)

1. Consulta o balanço hídrico por setor e período.
2. Compara setores (índice de perdas, perdas por ligação, tendência de vazão mínima noturna).
3. Investiga hidrômetros com padrão de submedição ou consumo zero prolongado.
4. Exporta relatório.

### J4 — Gestão (Gestora de Operações)

1. Visualiza indicadores consolidados: perdas, ocorrências abertas, tempo de resposta e reparo, custos.
2. Compara períodos; gera relatório mensal.

### J5 — Administração (Administradora da Organização)

1. Convida usuários e atribui papéis.
2. Cria credenciais de integração (chaves de API) para fontes de dados.
3. Consulta a trilha de auditoria.

## 5. Módulos do produto

| # | Módulo | Responsabilidade | Fronteira (não faz) |
|---|--------|------------------|---------------------|
| M1 | **Infrastructure Management** | Cadastro georreferenciado de setores, reservatórios, tubulações, hidrômetros, sensores | Não armazena leituras |
| M2 | **Smart Data Ingestion** | Receber leituras e arquivos (API, CSV/Parquet), autenticar fontes, garantir idempotência, registrar lotes | Não valida regras de negócio da leitura |
| M3 | **Data Processing Engine** | Validação, normalização de unidades, deduplicação, detecção de lacunas, flags de qualidade, agregações | Não decide se há vazamento |
| M4 | **AI Detection Engine** | Detecção de anomalias (estatística e ML), classificação da anomalia, evidências | Não cria incidente sozinho (sugere) |
| M5 | **Predictive Intelligence** | Previsão de consumo/demanda, score de risco de ativos e setores | Não executa ações |
| M6 | **Geospatial Intelligence** | Camadas de mapa, consultas espaciais, *vector tiles*, agregações espaciais | Não é dono do cadastro (lê de M1) |
| M7 | **Incident Management** | Suspeitas, incidentes, ordens de serviço, ciclo de vida, rótulos de resultado | Não detecta anomalias |
| M8 | **Automation Engine** | Regras de alerta, notificações, escalonamento, ações automáticas *não físicas* | Nunca aciona intervenção física |
| M9 | **Analytics & Reporting** | KPIs, balanço hídrico, relatórios, exportações | Não altera dados operacionais |
| M10 | **Administration & Security** | Organizações, usuários, papéis (RBAC), chaves de API, auditoria | — |

Fluxo principal entre módulos:

```mermaid
flowchart LR
    SRC[Fontes de dados<br/>sensores, hidrômetros,<br/>arquivos, simulador] --> M2[M2 Ingestion]
    M2 --> M3[M3 Processing]
    M3 --> M4[M4 Detection]
    M3 --> M5[M5 Predictive]
    M4 --> M7[M7 Incidents]
    M5 --> M7
    M4 --> M8[M8 Automation]
    M7 --> M8
    M8 --> USR[Usuários<br/>e-mail, in-app]
    M1[M1 Infrastructure] -.cadastro.-> M3
    M1 -.-> M6[M6 Geospatial]
    M7 --> M9[M9 Analytics]
    M3 --> M9
    M7 -. rótulos de resultado .-> M4
    M10[M10 Admin and Security] -. autorização .-> M2
    M10 -. autorização .-> M7
    M10 -. autorização .-> M9
```

## 6. Abordagem de inteligência artificial

A IA é organizada em camadas, da mais simples e explicável para a mais sofisticada.
Cada camada só é introduzida quando a anterior tem métricas registradas.

| Problema | Abordagem inicial (baseline) | Evolução | Avaliação |
|----------|------------------------------|----------|-----------|
| **Vazamento em setor** | Análise de **vazão mínima noturna (VMN)** vs. referência móvel; balanço de massa (entrada − consumo medido) | Modelos de resíduo (previsão de vazão esperada × observada); Isolation Forest sobre atributos do setor | Recall, precisão, tempo até detecção vs. ground truth |
| **Ruptura** | Detecção de mudança abrupta (queda de pressão + pico de vazão) com limiares robustos (mediana/MAD) | Detector de *change point* (ex.: CUSUM) | Idem, janela curta |
| **Falha de sensor** | Regras de qualidade: valor travado, fora de faixa física, ruído excessivo, lacunas | Classificador sobre atributos de qualidade | Precisão/recall por tipo de falha |
| **Classificação da ocorrência** | Regras sobre a assinatura do sinal | Classificador supervisionado (XGBoost) treinado com rótulos de resultado de campo | F1 por classe, matriz de confusão |
| **Previsão de consumo** | Sazonal ingênuo (mesmo horário, semana anterior) | Gradient boosting (XGBoost) com atributos de calendário, defasagens e clima simulado | MAPE/WAPE, backtesting com janela deslizante |
| **Risco de ativo/setor** | Score ponderado e documentado (idade, material, histórico, pressão) | Modelo de probabilidade de falha (XGBoost) calibrado | AUC, calibração, Brier |
| **Priorização** | Prioridade = f(volume estimado perdido, criticidade, clientes afetados, confiança) | Ajuste de pesos com resultados reais | Correlação com impacto observado |

Regras obrigatórias:

- **Divisão temporal** para treino/validação/teste (nunca embaralhar séries temporais).
- **Ground truth do simulador é isolado:** os rótulos dos eventos injetados ficam em armazenamento separado e nunca são lidos pelo motor de detecção, apenas pela avaliação.
- Todo modelo tem **cartão de modelo** (finalidade, dados, métricas, limitações, versão).
- Toda saída de modelo carrega `model_name`, `model_version` e `confidence`, além das evidências, da janela e das fontes de dados utilizadas e dos fatores da pontuação de risco (risco R15).
- Decisões humanas sobre saídas da IA (triagem, descarte com motivo, promoção, resultado de campo) ficam no histórico auditável.
- Linguagem da interface: **"suspeita"**, **"provável"**, **"confirmado em campo"** — nunca "vazamento detectado" sem verificação.

## 7. Simulador e dados sintéticos

### 7.1 Finalidade

Gerar a **TAVS Water Distribution Network**, fictícia, com histórico operacional e eventos
anômalos conhecidos, para desenvolver e **avaliar** o produto sem dados reais.

### 7.1.1 Ambiente geográfico: Vale das Águas *(decisão Q1, 2026-12-18)*

| Aspecto | Definição |
|---------|-----------|
| Nome | **Vale das Águas** — município fictício |
| População | ~60 mil habitantes |
| Inspiração | Geografia urbana e rural do interior de Sergipe, Brasil |
| Composição | Núcleo urbano com bairros fictícios, distritos e áreas rurais com abastecimento mais disperso |
| Coordenadas e infraestrutura | Inteiramente sintéticas: setores, bairros, reservatórios, tubulações e consumidores gerados pelo simulador |
| Mapa-base | Cartográfico público, quando aplicável, respeitando termos de uso e atribuição — somente para contexto regional (ver §7.1.2) |
| Restrição | Nenhuma rede real de abastecimento é reproduzida |
| Identificação | Toda a interface marca os dados operacionais como simulados |

### 7.1.2 Representação geográfica *(decisão A2, 2026-12-18)*

Objetivo: impedir qualquer associação entre a rede fictícia e ruas ou infraestrutura de municípios reais.

| Nível de zoom | O que aparece | Mapa-base |
|---------------|---------------|-----------|
| **Regional** (estado de Sergipe e entorno) | Localização aproximada do Vale das Águas como área sintética | Mapa-base cartográfico público, com atribuição |
| **Operacional** (município, setores, ativos) | Somente camadas sintéticas do HidrovIA: limites de setores, bairros fictícios, tubulações, reservatórios, sensores, hidrômetros, ocorrências | **Neutro**: fundo sem ruas, edificações ou nomes de lugares reais |

Regras:

- A área sintética é posicionada em região sem núcleo urbano real; o limite (*bounding box*) é definido e
  verificado na F2, com registro do critério usado.
- A troca entre mapa-base regional e fundo neutro é feita por faixa de zoom no estilo do mapa (F4).
- Nomes de bairros, ruas fictícias e reservatórios são gerados pelo simulador e não reutilizam nomes de locais reais de Sergipe.

### 7.2 Cenários de simulação *(decisão A1, 2026-12-18)*

| Parâmetro | `small` (dev/CI) | **`vale-das-aguas` (principal)** | `stress` (carga) |
|-----------|------------------|----------------------------------|------------------|
| Finalidade | Testes rápidos e CI | Demonstração e avaliação dos modelos | Testes de carga e desempenho |
| Hidrômetros | 2.000 | **~20.000** | até 100.000 |
| Setores | 3 | **12** | 50 |
| Reservatórios | 1 | **5** | 20 |
| Sensores IoT | 30 | **~120** | 500 |
| Trechos de tubulação | 30 | **~120** | 300 |
| Histórico | 2 meses | 12 meses | 12 meses |

- O cenário principal representa o Vale das Águas (~60 mil habitantes ≈ 20 mil ligações).
- Sensores e trechos do cenário principal seguem o **dimensionamento alternativo** aprovado (decisão P1,
  2026-12-18): ~10 sensores e ~10 trechos por setor — no mínimo 1 sensor de vazão na entrada de cada setor,
  pontos de pressão distribuídos e sensores de nível nos 5 reservatórios. Esse detalhamento permite localizar
  suspeitas dentro do setor, o que o dimensionamento proporcional (~100 sensores, ~60 trechos) não permitiria.
- O cenário `small` usa a mesma densidade por setor (3 setores ⇒ ~30 sensores e ~30 trechos).
- O cenário `stress` mantém os parâmetros do prompt original e é identificado como **ampliado**: não representa o Vale das Águas.
- O cenário `small` é um recorte reduzido do Vale das Águas.

Esses valores são parâmetros de simulação, não limites do sistema.

### 7.3 O que é simulado

- **Infraestrutura georreferenciada:** setores (polígonos), reservatórios (pontos), trechos (linhas), hidrômetros e sensores (pontos), com atributos (material, diâmetro, ano de instalação, tipo de cliente).
- **Consumo** por hidrômetro com padrões diário, semanal e sazonal; perfis residencial, comercial, industrial e público.
- **Vazão de entrada de setor** = consumo agregado + perdas reais de fundo + eventos + ruído.
- **Pressão**, com relação inversa à demanda; **nível de reservatórios** com ciclos de enchimento/esvaziamento.
- **Eventos anômalos injetados:** vazamentos progressivos, rupturas, falhas de sensor (travamento, deriva, ruído, ausência), submedição de hidrômetros, leituras ausentes e duplicadas.
- **Ordens de serviço históricas**, com custos e tempos de atendimento — entregues pelo contrato de importação de histórico de ocorrências ([08 §3.5](08-contratos-integracao-eventos.md#35-post-apiv1incidentsimports--histórico-de-ocorrências-planejado-f6)), disponível a partir da F6.

### 7.4 Requisitos do simulador

- **Reprodutível:** mesma semente + mesma configuração ⇒ mesmos dados (bit a bit).
- **Configurável:** arquivo de cenário (YAML) define tamanho, período, taxas de eventos e perfis.
- **Saídas separadas:** (a) dados operacionais, entregues ao produto pelos **mesmos contratos de ingestão** que uma fonte real usaria; (b) *ground truth* de eventos, gravado à parte.
- **Dois modos:** *backfill* histórico (arquivos em lote, com geração acelerada de períodos **passados**) e *live* (envio contínuo via API em tempo real, com `ts` sempre ≤ horário atual, respeitando o contrato de ingestão).
- **Preparação do ambiente:** a organização demo, o usuário administrador e a chave de API do simulador são criados por um comando administrativo exclusivo de desenvolvimento (F1). Dados operacionais **nunca** usam esse caminho.
- **Identificação:** todos os registros carregam `source = simulator` e a organização demo é marcada como simulada.
- **Cenários adversos** (risco R14): intermitência de abastecimento, sazonalidade forte, eventos sobrepostos, sensores degradados e cadastro inconsistente, para avaliar a generalização dos modelos.

> Simplificação assumida: o simulador é **estatístico**, não hidráulico. Não resolve equações de rede.
> Uma integração com modelagem hidráulica (EPANET/WNTR) fica como evolução no roadmap.

## 8. Requisitos transversais (resumo)

Segurança (autenticação, RBAC, isolamento por organização, auditoria), qualidade (testes, tipagem, CI),
observabilidade, idempotência e documentação de APIs. Detalhes em [03-requisitos.md](03-requisitos.md#2-requisitos-não-funcionais).

## 9. Premissas

- Desenvolvimento inicial por equipe reduzida; a arquitetura privilegia simplicidade operacional.
- O desenvolvimento usa o cenário `small`; o cenário principal `vale-das-aguas` (~28 milhões de leituras/ano) deve rodar em uma máquina de desenvolvimento comum com Docker Compose; o cenário `stress` pode exigir mais recursos (medido na F3).
- Leituras chegam com atraso e fora de ordem; o sistema deve tolerar isso.

## 10. Decisões e questões em aberto

Decisões registradas e questões pendentes: [10-riscos-dependencias.md §3 e §4](10-riscos-dependencias.md#3-decisões-do-responsável-pelo-produto-2026-12-18).
