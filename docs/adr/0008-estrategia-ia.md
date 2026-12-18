# ADR-0008 — Estratégia de IA: baseline estatístico, avaliação temporal, humano no ciclo

- **Status:** Proposto
- **Data:** 2026-12-18
- **Histórico:** 2026-12-18 proposto → 2026-12-18 correção de referência: registro de modelos em `platform.model_version`, conforme o [modelo de dados](../06-modelo-de-dados.md#33-detecção-predição-e-incidentes) (sem mudança de mérito; status inalterado)

## Contexto

A IA precisa ter finalidade operacional mensurável. No início **não há rótulos reais**: só o ground truth
do simulador e, com o tempo, os resultados de verificação em campo. Falsos positivos têm custo direto
(equipes deslocadas sem necessidade) e corroem a confiança no produto.

## Alternativas

| Opção | Prós | Contras |
|-------|------|---------|
| **A. Camadas: estatística de domínio → ML não supervisionado → ML supervisionado** | Explicável, avaliável desde o primeiro dia, evolui com rótulos | Primeiras versões menos "impressionantes" |
| B. ML supervisionado (XGBoost) desde o início com rótulos do simulador | Métricas altas cedo | Aprende o simulador, não a realidade; generaliza mal |
| C. Deep learning / IA generativa | — | Sem dados nem justificativa; difícil de explicar e avaliar |

## Decisão

**Opção A.**

1. **Detecção de domínio primeiro:** vazão mínima noturna, balanço de massa por setor, detecção de mudança abrupta, regras de qualidade de sensor. Estatística robusta (mediana/MAD) em vez de média/desvio-padrão.
2. **Não supervisionado** (Isolation Forest sobre atributos por setor) quando a camada 1 tiver métricas registradas.
3. **Supervisionado** (XGBoost) para classificação de ocorrências, risco de falha e previsão de consumo, usando rótulos de verificação em campo; ground truth do simulador apenas para avaliação e para *bootstrap* documentado.
4. **Avaliação:** divisão temporal (treino < validação < teste), backtesting com janela deslizante; métricas por versão gravadas em `platform.model_version.metrics` e no cartão de modelo; sempre comparar com baseline ingênuo.
5. **Rastreabilidade:** toda saída registra modelo, versão e confiança. Registro de modelos em tabela + artefatos no object storage; **MLflow** é adotado quando houver re-treinos recorrentes (novo ADR).
6. **Humano no ciclo:** modelos geram **suspeitas**; somente uma pessoa transforma em incidente e somente verificação de campo confirma um vazamento.
7. **IA generativa:** fora do escopo enquanto não houver caso de uso operacional mensurável.

## Consequências

- Cada detector entregue vem com relatório de avaliação reproduzível.
- Métricas sobre dados sintéticos são documentadas como **otimistas** e não representam desempenho em rede real.
- Atributos (*features*) ficam no backend e são reutilizados no treino, evitando divergência treino/inferência.
