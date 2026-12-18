# ADR-0002 — Monólito modular com API e worker

- **Status:** Proposto
- **Data:** 2026-12-18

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
