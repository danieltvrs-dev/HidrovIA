# ADR-0002 — Monólito modular com API e worker

- **Status:** Aceito com ajustes
- **Data:** 2026-12-18
- **Histórico:** 2026-12-18 proposto → 2026-12-18 revisão técnica (recomendação: aceitar com ajustes) → 2026-12-18 **aceito com ajustes** pelo responsável pelo produto

## Contexto

O produto tem dez módulos de domínio. A equipe é pequena, o domínio ainda está sendo descoberto e as
fronteiras entre módulos podem mudar. Há trabalho síncrono (API) e trabalho pesado assíncrono
(processamento de lotes, detecção).

## Alternativas

| Opção | Prós | Contras |
|-------|------|---------|
| **A. Monólito modular (API + worker do mesmo código)** | Um deploy, uma base de código, transações locais, refatoração barata | Exige disciplina para manter fronteiras |
| B. Microsserviços por módulo | Escala e deploy independentes | Complexidade operacional, consistência distribuída, custo alto para equipe pequena; fronteiras ainda instáveis |
| C. Monólito sem módulos | Mais rápido no início | Acoplamento crescente; extração futura inviável |

## Decisão

**Opção A.** Um pacote Python `hidrovia` com módulos em `modules/<nome>/`, cada um com camadas
`api / application / domain / infrastructure` e interface pública `public.py`. Dois processos:
**API** (FastAPI) e **worker** (fila assíncrona), executando o mesmo código.

Fronteiras garantidas por:

- `import-linter` no CI (contratos de dependência entre módulos e camadas);
- um schema PostgreSQL por módulo, sem *joins* entre schemas fora de *views* de leitura publicadas;
- comunicação entre módulos por interface pública síncrona ou por eventos de domínio.

## Consequências

- Extração futura de um módulo para serviço é possível sem reescrever o domínio.
- Um bug pode derrubar a API inteira; mitigado por testes e por isolar trabalho pesado no worker.
- Escala horizontal por processo (N APIs, N workers), não por módulo.

## Revisão técnica (2026-12-18)

**Decisão recomendada:** aceitar com ajustes.

**Justificativa:** o domínio ainda está sendo descoberto, a equipe é pequena e o produto precisa de
transações locais entre cadastro, telemetria e incidentes. Microsserviços agora trariam custo operacional
sem benefício mensurável. A separação em módulos com fronteiras verificadas preserva a opção de extração futura.

**Alternativas:** microsserviços (rejeitado: complexidade distribuída prematura) e monólito sem módulos
(rejeitado: acoplamento crescente e extração inviável) — detalhadas acima.

**Consequências:** um único deploy e um único modelo de domínio; exige disciplina, garantida por ferramentas
no CI; escala por processo e não por módulo.

**Pontos frágeis encontrados e ajustes propostos:**

| # | Ponto | Ajuste |
|---|-------|--------|
| 1 | A regra "módulos não leem tabelas de outros" conflitava com `geospatial`, que precisa gerar *vector tiles* sobre o cadastro de `infrastructure` | Permitir leitura apenas de **views de leitura publicadas** pelo módulo dono, tratadas como contrato público (já registrado em [C4 §3](../05-arquitetura-c4.md#3-estrutura-interna-do-monólito-modular)) |
| 2 | A triagem de suspeitas (módulo `incidents`) alteraria uma tabela de `detection` | `detection` é dono de `suspicion`; `incidents` altera o estado somente pela interface pública (registrado em [06 §3.3](../06-modelo-de-dados.md#33-detecção-predição-e-incidentes)) |
| 3 | Interfaces públicas chamadas item a item causariam lentidão na validação em lote (ex.: verificar 10 mil dispositivos) | `public.py` deve oferecer operações em lote (ex.: `resolve_devices(codes)`) |
| 4 | Pastas de módulos vazias criadas antecipadamente | Criar cada módulo apenas na fase em que é implementado |
| 5 | Contratos do `import-linter` não especificados | Definir na F1: independência entre módulos (exceto `public.py`), camadas internas e proibição de `domain` importar frameworks |

## Aceitação (2026-12-18)

Decisão aceita pelo responsável pelo produto, com os ajustes 1–5 da revisão técnica incorporados como
**regras obrigatórias**:

1. Leitura entre módulos somente por *views* de leitura publicadas pelo módulo dono, tratadas como contrato público
   (usadas por `geospatial` e `analytics`).
2. Cada entidade tem um único módulo dono; outros módulos alteram seu estado apenas pela interface pública
   (ex.: `suspicion` pertence a `detection`; a triagem em `incidents` usa a interface pública).
3. Interfaces públicas oferecem operações em lote quando usadas em processamento de volume.
4. A pasta de cada módulo é criada somente na fase em que o módulo é implementado.
5. Os contratos do `import-linter` são definidos na F1 e executados no CI desde o primeiro código.
