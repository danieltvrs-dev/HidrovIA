# 01 — Visão Geral do Produto

## 1. Declaração de visão

> Transformar dados operacionais de redes de distribuição de água em **decisões priorizadas e verificáveis**,
> reduzindo perdas e o tempo entre o surgimento de uma anomalia e sua resolução em campo.

**HidrovIA — by TAVS Systems** é uma plataforma de inteligência operacional para companhias de
saneamento, concessionárias e gestores de infraestrutura hídrica. Ela integra telemetria,
cadastro de infraestrutura, análise geoespacial e modelos de detecção para apontar **onde**
provavelmente há um problema, **quão grave** ele é e **o que fazer primeiro**.

## 2. O problema

Redes de distribuição perdem uma parcela relevante da água produzida. As perdas se dividem em:

- **Perdas reais (físicas):** vazamentos visíveis e não visíveis, rupturas, extravasamentos de reservatórios.
- **Perdas aparentes (comerciais):** submedição de hidrômetros, fraudes, erros de leitura e de cadastro.

Os obstáculos operacionais mais comuns:

| Obstáculo | Consequência |
|-----------|--------------|
| Vazamentos não visíveis demoram a ser percebidos | Água perdida por semanas ou meses |
| Sensores e hidrômetros com falha geram dados ruins | Decisões baseadas em dados errados; alarmes falsos |
| Sistemas isolados (telemetria, cadastro, comercial, OS) | Ninguém vê o quadro completo |
| Grande volume de dados sem tratamento | Analistas gastam tempo limpando dados, não decidindo |
| Ocorrências sem priorização objetiva | Equipes de campo atendem o que grita mais alto, não o que custa mais |

## 3. Proposta de valor

1. **Um só lugar para dados de rede:** cadastro georreferenciado + telemetria + ocorrências.
2. **Qualidade de dados explícita:** cada leitura passa por validação; problemas são registrados, não escondidos.
3. **Detecção assistida:** modelos estatísticos e de *machine learning* apontam **suspeitas**, com evidências e nível de confiança.
4. **Priorização por risco e impacto:** volume estimado perdido, criticidade do ativo, clientes afetados.
5. **Ciclo fechado:** suspeita → verificação humana → incidente → ordem de serviço → resultado em campo → realimentação dos modelos.
6. **Indicadores gerenciais:** balanço hídrico, índice de perdas, tempo de resposta e de reparo.

## 4. Princípios do produto

1. **A IA sugere, pessoas decidem.** Nenhuma intervenção física é disparada automaticamente. Uma suspeita só vira vazamento *confirmado* após verificação em campo registrada por uma pessoa.
2. **Transparência.** Toda detecção mostra *por que* foi gerada (sinal, desvio, janela, modelo e versão).
3. **Dados ruins são um achado, não um ruído.** Falha de sensor é uma ocorrência própria, não deve virar falso alarme de vazamento.
4. **Mensurável.** Cada modelo tem métricas, conjunto de teste temporal e versão registrada.
5. **Simples antes de sofisticado.** Linha de base estatística antes de ML; monólito modular antes de microsserviços.
6. **Multiorganização desde o início.** Dados de uma organização nunca são visíveis para outra.

## 5. Personas

| Persona | Papel | Necessidades principais |
|---------|-------|-------------------------|
| **Marina — Gestora de Operações** | Responde pelos indicadores de perdas e pelo orçamento de manutenção | Visão consolidada, tendências, custos, relatórios |
| **Carlos — Analista de Controle de Perdas** | Investiga setores com perdas elevadas | Balanço hídrico por setor, vazão mínima noturna, anomalias com evidência |
| **Júlia — Operadora do CCO** | Monitora a rede em tempo quase real no Centro de Controle Operacional | Alertas priorizados, mapa, triagem rápida, abertura de incidentes |
| **Roberto — Supervisor de Campo** | Distribui e acompanha ordens de serviço | Fila de OS por prioridade e localização, registro de resultado |
| **Ana — Administradora da Organização** | Gerencia usuários, permissões e integrações | Controle de acesso, auditoria, credenciais de integração |
| **Equipe TAVS — Administração da Plataforma** | Opera o produto como SaaS | Provisionamento de organizações, observabilidade |

> Técnicos de campo usarão um app móvel em fase futura; no MVP, o resultado de campo é registrado pelo supervisor na interface web.

## 6. Posicionamento

- **Não é** um SCADA: o HidrovIA não comanda válvulas nem bombas. Ele consome dados de sistemas de supervisão.
- **Não é** um sistema comercial de faturamento: consome leituras de consumo, não emite contas.
- **Não é** um chatbot: a IA tem função operacional e mensurável (detecção, classificação, previsão, priorização).
- **É** a camada de inteligência e de gestão de ocorrências entre os dados da rede e as equipes de campo.

## 7. Identidade

- Assinatura: **HidrovIA — by TAVS Systems** (TAVS aparece apenas como endossante).
- Direção visual: Enterprise SaaS moderno, minimalista, com hierarquia clara de dados.

| Cor | Hex | Uso sugerido |
|-----|-----|--------------|
| Deep Navy | `#101D2B` | Fundo de navegação, texto principal em modo claro |
| Navy Blue | `#263B50` | Superfícies secundárias, cabeçalhos |
| Aqua Teal | `#36C9B5` | Cor de destaque da marca, ações primárias |
| Water Mint | `#A8E5D9` | Realces suaves, estados selecionados |

Cores de **severidade** (crítico, alto, médio, baixo) e de **dados** em gráficos serão definidas no design system
(Fase 4), validadas para contraste (WCAG AA) e daltonismo — não devem reutilizar a cor da marca para significar "OK".

## 8. Cenário de demonstração

O desenvolvimento usa a **TAVS Water Distribution Network**, uma rede fictícia gerada por simulador
reproduzível (ver [PRD §7](02-prd-v1.md#7-simulador-e-dados-sintéticos)), que abastece o
**Vale das Águas**: um município fictício de aproximadamente 60 mil habitantes, inspirado na geografia
urbana e rural do interior de Sergipe, Brasil.

- Coordenadas, setores, bairros, reservatórios, tubulações e consumidores são **inteiramente sintéticos**.
- Nenhuma rede real de abastecimento é reproduzida.
- Toda a interface identifica os dados operacionais como **"Dados simulados"**.
