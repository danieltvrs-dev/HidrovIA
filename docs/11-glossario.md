# 11 — Glossário

| Termo | Definição |
|-------|-----------|
| **Setor de distribuição / DMC** | Área da rede com entradas e saídas medidas (Distrito de Medição e Controle; em inglês, DMA). Unidade básica do balanço hídrico. |
| **Macromedição** | Medição de vazão nas entradas/saídas de setores e reservatórios. |
| **Micromedição** | Medição do consumo no cliente, pelo hidrômetro. |
| **Hidrômetro** | Medidor de consumo de água do cliente. Pode ser convencional (leitura periódica) ou inteligente (leitura horária). |
| **Ligação** | Conexão de um cliente à rede; base para o indicador de perdas por ligação. |
| **Perdas reais (físicas)** | Água que sai da rede por vazamentos, rupturas e extravasamentos. |
| **Perdas aparentes (comerciais)** | Água consumida mas não medida ou não faturada (submedição, fraude, erro de cadastro). |
| **Balanço hídrico** | Comparação entre o volume que entra no sistema e o consumo autorizado, para estimar perdas (modelo de referência da IWA). |
| **Índice de perdas na distribuição (IPD)** | (Volume de entrada − consumo medido) ÷ volume de entrada, em %. |
| **Perdas por ligação** | Volume perdido por ligação por dia (L/ligação·dia). Comparável entre setores de tamanhos diferentes. |
| **Vazão mínima noturna (VMN)** | Menor vazão de entrada de um setor, normalmente de madrugada, quando o consumo é mínimo. Aumentos persistentes indicam vazamento. |
| **mca** | Metro de coluna d'água: unidade de pressão usual em saneamento (1 mca ≈ 9,81 kPa). |
| **Vazamento progressivo** | Vazamento que cresce gradualmente ao longo de dias ou semanas. |
| **Ruptura** | Falha súbita da tubulação com grande vazão; queda brusca de pressão. |
| **Anomalia** | Desvio estatístico detectado em um sinal. Não implica um problema físico. |
| **Suspeita** | Agrupamento de anomalias que indica um possível problema, com confiança e evidências. Requer triagem humana. |
| **Incidente** | Ocorrência aceita por uma pessoa para investigação e tratamento. |
| **Ordem de serviço (OS)** | Tarefa de campo vinculada a um incidente. |
| **Resultado de verificação** | Registro humano do que foi encontrado em campo; única fonte que **confirma** um vazamento. |
| **Vale das Águas** | Município fictício (~60 mil habitantes, inspirado no interior de Sergipe) abastecido pela rede simulada *TAVS Water Distribution Network*. Toda a sua infraestrutura e todos os seus dados são sintéticos. |
| **Ground truth** | Registro dos eventos injetados pelo simulador; usado apenas para avaliar detectores. |
| **Flag de qualidade** | Classificação de uma leitura: `good`, `suspect`, `bad`, `estimated`. |
| **CCO** | Centro de Controle Operacional da companhia. |
| **SCADA** | Sistema de supervisão e aquisição de dados de equipamentos de campo. |
| **AMI** | Infraestrutura de medição avançada (hidrômetros inteligentes com comunicação). |
| **Outbox transacional** | Padrão em que eventos são gravados na mesma transação da mudança de dados e publicados depois, sem perdas. |
| **RLS** | Row-Level Security: políticas do PostgreSQL que filtram linhas por organização. |
| **Hypertable** | Tabela do TimescaleDB particionada automaticamente por tempo. |
| **Vector tiles (MVT)** | Recortes de dados geográficos em formato vetorial, entregues por nível de zoom. |
| **Cartão de modelo** | Documento que descreve finalidade, dados, métricas, limitações e versão de um modelo. |
