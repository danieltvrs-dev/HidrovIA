# Reprodução do ambiente local

> Guia de reprodução do ambiente de ferramentas do HidrovIA. Criado na E1 (2026-12-18).
> Nesta etapa, o ambiente contém apenas as ferramentas de desenvolvimento do backend; banco, API, worker e
> Compose entram nas próximas entregas e serão acrescentados a este guia.

## Pré-requisitos

| Ferramenta | Versão | Observação |
|------------|--------|------------|
| Git | 2.40 ou superior | — |
| uv | **0.14.0** (exata) | Gerencia o Python e as dependências; outra versão é recusada pelo projeto (`required-version`) |
| Python | 3.13 | Não precisa ser instalado à parte: o `uv` instala a versão do `.python-version` |
| GNU make | 4.x | **Opcional.** Cada alvo do `Makefile` tem o comando equivalente abaixo. No Windows: `winget install --id ezwinports.make -e` |
| Docker | — | Necessário a partir da E2 |

As versões e suas justificativas estão em [versoes.md](versoes.md).

## 1. Clonar o repositório

```bash
git clone https://github.com/danieltvrs-dev/HidrovIA.git
cd HidrovIA
```

O `.gitattributes` mantém todos os arquivos de texto com fim de linha **LF**, inclusive no Windows. Em
um clone feito antes da E1, normalize a cópia de trabalho uma vez:

```bash
git rm --cached -r -q .
git reset --hard
```

> `git reset --hard` descarta alterações locais não commitadas. Faça isso apenas com a árvore limpa.

## 2. Instalar o uv

Use a versão fixada, **0.14.0**. Opções:

| Sistema | Comando |
|---------|---------|
| Windows (PowerShell) | `powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/0.14.0/install.ps1 \| iex"` |
| Linux e macOS | `curl -LsSf https://astral.sh/uv/0.14.0/install.sh \| sh` |
| Com Python já instalado | `pipx install uv==0.14.0` |

Confira:

```bash
uv --version   # uv 0.14.0
```

## 3. Instalar o Python e as dependências

```bash
uv python install                       # instala o Python do .python-version (3.13)
uv lock --check --directory backend     # falha se o uv.lock estiver desatualizado
uv sync --locked --directory backend    # cria backend/.venv exatamente como no uv.lock
```

**`--locked` ou `--frozen`:**

| Opção | Comportamento | Uso |
|-------|---------------|-----|
| `uv sync --locked` | Instala pelo `uv.lock` e **falha** se o lock estiver desatualizado em relação ao `pyproject.toml` | Padrão: desenvolvimento e CI |
| `uv sync --frozen` | Instala pelo `uv.lock` **sem verificar** se ele está atualizado | Somente quando o lock já foi verificado (por exemplo, por `uv lock --check`) |

Comportamento verificado na E1: com o `pyproject.toml` alterado e o lock antigo, `--frozen` terminou com
sucesso, e `--locked` e `uv lock --check` falharam.

## 4. Verificar o ambiente

```bash
uv run --locked --directory backend python --version   # Python 3.13.x
uv run --locked --directory backend ruff --version     # ruff 0.17.8
uv run --locked --directory backend mypy --version     # mypy 2.5.0
uv run --locked --directory backend pytest --version   # pytest 9.2.0
```

## 5. Executar as verificações

| `make` | Comando equivalente | O que faz |
|--------|---------------------|-----------|
| `make sync` | `uv sync --locked --directory backend` | Instala o ambiente pelo lock |
| `make lock-check` | `uv lock --check --directory backend` | Falha se o lock estiver desatualizado |
| `make lint` | `uv run --locked --directory backend ruff check .` e `… ruff format --check .` | Lint e formatação |
| `make format` | `uv run --locked --directory backend ruff format .` | Aplica a formatação |
| `make typecheck` | `uv run --locked --directory backend mypy` | Tipos (modo estrito) |
| `make test` | `uv run --locked --directory backend pytest` | Testes |
| `make check` | Os quatro acima, em sequência | Verificação completa |

Os testes da E1 (`backend/tests/test_environment.py`) verificam se o Python em uso é o do
`.python-version`, se `requires-python` está coerente com ele, se o `uv.lock` existe e se o
`.env.example` não tem valores em variáveis sensíveis.

## 6. Variáveis de ambiente

```bash
cp .env.example .env
```

O `.env` nunca é versionado. Na E1 ainda não há variáveis; cada entrega acrescenta as suas ao `.env.example`.

## 7. Atualizar uma dependência de forma controlada

1. Crie uma branch própria, por exemplo `chore/update-ruff`.
2. Altere a versão em `backend/pyproject.toml` (ferramentas diretas) ou atualize só o pacote no lock:
   `uv lock --upgrade-package <pacote> --directory backend`.
3. Rode `uv lock --directory backend` e `uv sync --locked --directory backend`.
4. Rode `make check` (ou os comandos equivalentes).
5. Atualize [versoes.md](versoes.md), com a justificativa e uma linha no histórico.
6. Abra um PR só com essa atualização; commit no padrão `chore(deps): …`.

O Dependabot abre PRs semanais de atualização para as dependências do backend (`.github/dependabot.yml`);
eles seguem a mesma revisão.

## 8. Validações registradas

| Data | Validação | Ambiente | Resultado |
|------|-----------|----------|-----------|
| 2026-12-18 | Alvos `help`, `sync`, `lock-check`, `lint`, `typecheck`, `test` e `check` executados com **GNU Make 4.4.1** | Windows 11, PowerShell | Todos com código de saída 0; `up` termina com erro, como esperado até a E2 |
| 2026-12-18 | Reprodução **isolada**: cópia dos arquivos versionados, sem `.venv`, com cache do uv vazio e Python 3.13.18 baixado pelo `uv python install`; `uv lock --check`, `uv sync --locked` (19 pacotes) e `make check` | Mesmo computador (Windows 11), pastas temporárias | Sucesso; 4 testes passaram |
| 2026-12-18 | Teste negativo: `pyproject.toml` alterado sem regenerar o lock | Mesma cópia isolada, Git Bash | `make lock-check`, `make sync` e `make test` falharam, como esperado |

> **Isolado não é o mesmo que máquina limpa.** A reprodução isolada não reaproveitou ambiente virtual,
> cache nem o Python do sistema, mas rodou no mesmo computador, com Git, uv e make já instalados. A
> reprodução em máquina física (ou virtual) completamente limpa, seguindo apenas este guia, continua
> pendente (critério M1 do plano da Fase 1).
