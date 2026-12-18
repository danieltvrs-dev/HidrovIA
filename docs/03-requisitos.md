# 03 — Requisitos Funcionais e Não Funcionais

Prioridade (MoSCoW): **M** = Must (MVP), **S** = Should (MVP se houver capacidade), **C** = Could (pós-MVP), **W** = Won't (fora desta versão).

## 1. Requisitos funcionais

### M1 — Infrastructure Management

| ID | Requisito | Prio |
|----|-----------|------|
| RF-INF-01 | Cadastrar, consultar, atualizar e desativar setores de distribuição com geometria de polígono | M |
| RF-INF-02 | Cadastrar reservatórios (ponto, capacidade, cotas mínima/máxima) | M |
| RF-INF-03 | Cadastrar trechos de tubulação (linha, material, diâmetro, ano de instalação, setor) | M |
| RF-INF-04 | Cadastrar hidrômetros (ponto, setor, categoria de cliente, data de instalação, modelo, status) | M |
| RF-INF-05 | Cadastrar sensores IoT (tipo: pressão, vazão, nível; ponto; ativo associado; faixa física válida; unidade) | M |
| RF-INF-06 | Importar cadastro em lote (GeoJSON/CSV) com relatório de erros por linha | M |
| RF-INF-07 | Manter histórico de alterações de cadastro (quem, quando, o quê) | S |
| RF-INF-08 | Associar sensores de vazão como medidores de entrada/saída de setor (macromedição) | M |

### M2 — Smart Data Ingestion

| ID | Requisito | Prio |
|----|-----------|------|
| RF-ING-01 | Receber leituras em lote via API REST autenticada por chave de integração | M |
| RF-ING-02 | Receber arquivos CSV e Parquet de leituras (upload) e processá-los de forma assíncrona | M |
| RF-ING-03 | Garantir idempotência por `Idempotency-Key` de lote e por chave natural da leitura | M |
| RF-ING-04 | Registrar cada lote (origem, recebido em, quantidade, status, erros) | M |
| RF-ING-05 | Rejeitar com erro descritivo payloads fora do contrato (esquema), sem perder o lote inteiro por erros parciais | M |
| RF-ING-06 | Aceitar leituras atrasadas e fora de ordem | M |
| RF-ING-07 | Receber dados via MQTT ou Kafka | C |
| RF-ING-08 | Conectores para APIs externas (pull agendado) | C |

### M3 — Data Processing Engine

| ID | Requisito | Prio |
|----|-----------|------|
| RF-PRC-01 | Validar leitura: dispositivo existe e está ativo, timestamp plausível, valor dentro da faixa física | M |
| RF-PRC-02 | Normalizar unidades para a unidade canônica do tipo de medição | M |
| RF-PRC-03 | Deduplicar leituras (mesmo dispositivo, mesmo timestamp, mesma medida) | M |
| RF-PRC-04 | Detectar lacunas de leitura e registrá-las como problemas de qualidade | M |
| RF-PRC-05 | Atribuir *flag* de qualidade a cada leitura (`good`, `suspect`, `bad`, `estimated`) | M |
| RF-PRC-06 | Detectar padrões de falha de sensor: valor travado, deriva, ruído excessivo, fora de faixa | M |
| RF-PRC-07 | Gerar agregados por setor e período (horário, diário) | M |
| RF-PRC-08 | Calcular indicador de saúde de cada dispositivo | S |
| RF-PRC-09 | Reprocessar um intervalo de dados após correção de cadastro | S |
| RF-PRC-10 | Imputação de lacunas curtas, marcada como `estimated` | C |

### M4 — AI Detection Engine

| ID | Requisito | Prio |
|----|-----------|------|
| RF-DET-01 | Calcular vazão mínima noturna (VMN) por setor e detectar desvios em relação à referência | M |
| RF-DET-02 | Calcular balanço de massa por setor (entrada − consumo medido) e detectar tendências | M |
| RF-DET-03 | Detectar rupturas por mudança abrupta de pressão e vazão | M |
| RF-DET-04 | Detectar anomalias multivariadas por setor com modelo não supervisionado | S |
| RF-DET-05 | Gerar **suspeita** com evidências: sinal, janela, valor esperado vs. observado, modelo e versão, confiança | M |
| RF-DET-06 | Suprimir ou rebaixar suspeitas quando os sensores envolvidos têm qualidade ruim | M |
| RF-DET-07 | Agrupar detecções repetidas do mesmo fenômeno em uma única suspeita | M |
| RF-DET-08 | Classificar o tipo provável da ocorrência (vazamento, ruptura, falha de sensor, consumo atípico) | S |
| RF-DET-09 | Detectar hidrômetros com consumo zero prolongado ou padrão de submedição | S |
| RF-DET-10 | Avaliar detectores contra *ground truth* do simulador e registrar métricas por versão | M |

### M5 — Predictive Intelligence

| ID | Requisito | Prio |
|----|-----------|------|
| RF-PRD-01 | Prever consumo/vazão de entrada por setor (horizonte de 7 dias) | S |
| RF-PRD-02 | Calcular score de risco por trecho de tubulação e por setor, com fatores explicativos | M (heurístico) / S (ML) |
| RF-PRD-03 | Registrar previsões para comparação posterior com o realizado | S |
| RF-PRD-04 | Backtesting temporal e métricas por versão de modelo | S |

### M6 — Geospatial Intelligence

| ID | Requisito | Prio |
|----|-----------|------|
| RF-GEO-01 | Exibir mapa com camadas: setores, tubulações, reservatórios, sensores, hidrômetros, suspeitas, incidentes | M |
| RF-GEO-02 | Colorir setores por indicador selecionado (risco, perdas, suspeitas abertas) | M |
| RF-GEO-03 | Servir camadas grandes (100 mil hidrômetros) de forma performática (*vector tiles* ou agregação) | M |
| RF-GEO-04 | Consultas espaciais: ativos em raio, ativos de um setor, trechos próximos a uma suspeita | M |
| RF-GEO-05 | Mapa de calor de ocorrências históricas | S |

### M7 — Incident Management

| ID | Requisito | Prio |
|----|-----------|------|
| RF-INC-01 | Listar e filtrar suspeitas; triagem: descartar (motivo obrigatório), observar, promover a incidente | M |
| RF-INC-02 | Criar incidente manualmente ou a partir de suspeitas; vincular várias suspeitas | M |
| RF-INC-03 | Ciclo de vida do incidente com máquina de estados e transições auditadas | M |
| RF-INC-04 | Calcular prioridade do incidente com fatores visíveis; permitir ajuste manual justificado | M |
| RF-INC-05 | Criar ordens de serviço (tipos: pesquisa de vazamento, reparo, troca de hidrômetro, manutenção de sensor) | M |
| RF-INC-06 | Atribuir OS a equipe; registrar status, datas, custo, materiais e resultado | M |
| RF-INC-07 | Registrar **resultado de verificação** (confirmado / não encontrado / outra causa), que alimenta rótulos | M |
| RF-INC-08 | Linha do tempo do incidente (eventos, comentários, mudanças de status) | M |
| RF-INC-09 | SLA por prioridade com indicação de atraso | S |
| RF-INC-10 | Anexos (fotos, documentos) | C |

### M8 — Automation Engine

| ID | Requisito | Prio |
|----|-----------|------|
| RF-AUT-01 | Regras de alerta configuráveis (condição sobre evento → ação de notificação) | M |
| RF-AUT-02 | Notificações in-app | M |
| RF-AUT-03 | Notificações por e-mail (em dev, capturadas por servidor SMTP local) | S |
| RF-AUT-04 | Escalonamento quando incidente excede SLA | S |
| RF-AUT-05 | Webhooks de saída assinados para sistemas externos | C |
| RF-AUT-06 | Supressão de alertas repetidos (janela de silêncio) | M |
| RF-AUT-07 | Automação **nunca** dispara intervenção física; no máximo cria rascunho de OS para aprovação humana | M |

### M9 — Analytics & Reporting

| ID | Requisito | Prio |
|----|-----------|------|
| RF-ANL-01 | Balanço hídrico simplificado por setor e período (volume de entrada, consumo medido, perdas estimadas) | M |
| RF-ANL-02 | KPIs: índice de perdas na distribuição (%), perdas por ligação (L/ligação·dia), VMN | M |
| RF-ANL-03 | KPIs operacionais: incidentes abertos, tempo até triagem, tempo até reparo, custo | M |
| RF-ANL-04 | Painel de qualidade de dados (cobertura, lacunas, dispositivos com falha) | M |
| RF-ANL-05 | Painel de desempenho dos modelos (métricas por versão) | S |
| RF-ANL-06 | Exportação CSV de tabelas e relatórios | M |
| RF-ANL-07 | Relatório mensal em PDF | C |

### M10 — Administration & Security

| ID | Requisito | Prio |
|----|-----------|------|
| RF-ADM-01 | Autenticação de usuários (login, logout, renovação de sessão) | M |
| RF-ADM-02 | Papéis e permissões (RBAC) — ver matriz abaixo | M |
| RF-ADM-03 | Isolamento de dados por organização em todas as consultas | M |
| RF-ADM-04 | Gestão de usuários da organização (convidar, desativar, alterar papel) | M |
| RF-ADM-05 | Chaves de API para integrações, com escopo, expiração e revogação; armazenadas como hash | M |
| RF-ADM-06 | Trilha de auditoria de ações sensíveis (login, mudanças de papel, triagem, transições de incidente, chaves) | M |
| RF-ADM-07 | SSO via OIDC | C |
| RF-ADM-08 | MFA | C |

#### Matriz RBAC inicial

| Permissão | Admin Org | Gestor | Analista | Operador | Supervisor de campo | Leitor |
|-----------|:-:|:-:|:-:|:-:|:-:|:-:|
| Ver mapa, painéis, KPIs | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |
| Editar cadastro de infraestrutura | ✓ | | ✓ | | | |
| Triar suspeitas | ✓ | ✓ | ✓ | ✓ | | |
| Criar/editar incidentes | ✓ | ✓ | ✓ | ✓ | ✓ | |
| Criar/atribuir/fechar OS | ✓ | ✓ | | | ✓ | |
| Configurar regras de alerta | ✓ | ✓ | | | | |
| Gerenciar usuários e chaves de API | ✓ | | | | | |
| Ver auditoria | ✓ | ✓ | | | | |

Permissões são verificadas no backend por **permissão**, não por nome de papel, para permitir papéis customizados no futuro.

## 2. Requisitos não funcionais

### Segurança

| ID | Requisito |
|----|-----------|
| RNF-01 | Senhas com hash Argon2id; nunca registradas em log |
| RNF-02 | Tokens de acesso de curta duração (≤ 15 min) + token de renovação rotativo revogável |
| RNF-03 | Isolamento por organização aplicado em duas camadas: filtro na aplicação **e** Row-Level Security no PostgreSQL |
| RNF-04 | Toda entrada validada por esquema (Pydantic) com limites de tamanho de payload e de lote |
| RNF-05 | Segredos apenas via variáveis de ambiente / gerenciador de segredos; `.env` fora do controle de versão; varredura de segredos no CI |
| RNF-06 | Cabeçalhos de segurança HTTP, CORS restrito, *rate limiting* na ingestão e no login |
| RNF-07 | Auditoria imutável para a aplicação (somente inserção) |
| RNF-08 | Dependências verificadas no CI (vulnerabilidades conhecidas) |

### Desempenho e escala (referência: perfil `full` do simulador)

| ID | Requisito |
|----|-----------|
| RNF-10 | Ingestão sustentada de ≥ 2.000 leituras/s em lote em uma única instância de worker |
| RNF-11 | Latência p95 da ingestão contínua até a leitura estar consultável: < 60 s |
| RNF-12 | APIs de consulta de painel: p95 < 500 ms para períodos de até 30 dias por setor |
| RNF-13 | Mapa com 100 mil hidrômetros renderizado de forma fluida (via *vector tiles*/agrupamento) |
| RNF-14 | Armazenamento de séries temporais com compressão e política de retenção configurável |

### Confiabilidade e dados

| ID | Requisito |
|----|-----------|
| RNF-20 | Operações de ingestão e de criação via API idempotentes |
| RNF-21 | Processamento assíncrono com novas tentativas, *backoff* e fila de mensagens mortas |
| RNF-22 | Eventos de domínio publicados via *outbox* transacional (sem perda entre gravação e publicação) |
| RNF-23 | Migrações de banco versionadas (Alembic), reversíveis quando possível |
| RNF-24 | Backup diário do banco com procedimento de restauração documentado e testado |
| RNF-25 | Timestamps armazenados em UTC (`timestamptz`); exibição no fuso da organização |
| RNF-26 | Unidades canônicas internas: vazão em **L/s**, pressão em **mca**, volume em **m³** (nível em **m**). Toda leitura recebida declara sua unidade; unidades desconhecidas ou incompatíveis com a medida são rejeitadas; conversões ocorrem em um único componente, com fatores documentados e testes unitários (decisão Q7) |

### Qualidade e manutenibilidade

| ID | Requisito |
|----|-----------|
| RNF-30 | Código Python tipado (mypy em modo estrito nos módulos de domínio) e formatado/lintado (Ruff) |
| RNF-31 | Frontend em TypeScript estrito, ESLint, testes com Vitest |
| RNF-32 | Fronteiras entre módulos verificadas automaticamente (import-linter) |
| RNF-33 | Testes unitários para regras de domínio; testes de integração com PostgreSQL real (containers) |
| RNF-34 | Cobertura mínima inicial de 80% nos módulos de domínio (não é meta para o código de UI) |
| RNF-35 | CI executa lint, tipos, testes e build em todo *pull request* |
| RNF-36 | API documentada por OpenAPI gerado automaticamente; cliente TypeScript gerado a partir dele |

### Observabilidade

| ID | Requisito |
|----|-----------|
| RNF-40 | Logs estruturados em JSON com `request_id`, `organization_id`, `user_id` (sem dados sensíveis) |
| RNF-41 | Endpoints de *health* (liveness/readiness) para API e worker |
| RNF-42 | Métricas Prometheus (latência, erros, filas, lotes processados) — fase posterior |
| RNF-43 | Dashboards Grafana — fase posterior |

### Usabilidade e acessibilidade

| ID | Requisito |
|----|-----------|
| RNF-50 | Interface responsiva (desktop prioritário; tablet suportado) |
| RNF-51 | Contraste WCAG 2.1 AA; severidade nunca indicada apenas por cor |
| RNF-52 | Interface em pt-BR, com textos externalizados para futura internacionalização; código, API e identificadores em inglês (decisão Q4) |
| RNF-53 | Indicação visível "Dados simulados" em todas as telas que exibem dados operacionais do Vale das Águas |

### IA responsável

| ID | Requisito |
|----|-----------|
| RNF-60 | Toda saída de modelo registra modelo, versão, parâmetros, confiança, evidências, janela e fontes de dados utilizadas e fatores da pontuação de risco (risco R15) |
| RNF-61 | Avaliação com divisão temporal; *ground truth* isolado do motor de detecção |
| RNF-62 | Cartão de modelo para cada modelo em produção |
| RNF-63 | Nenhuma ação física automática; decisões de intervenção são humanas e auditadas |
| RNF-64 | Avaliação de generalização: cada modelo é avaliado também em cenários adversos do simulador diferentes do cenário de treino (risco R14) |
