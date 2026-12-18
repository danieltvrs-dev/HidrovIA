"""Verificações do ambiente de desenvolvimento (E1 — reprodutibilidade).

Não testam funcionalidade do produto: garantem que o ambiente instalado corresponde
às versões fixadas no repositório e que o exemplo de variáveis não contém segredos.
"""

import re
import sys
import tomllib
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
BACKEND_DIR = REPO_ROOT / "backend"

SENSITIVE_NAME = re.compile(r"(SECRET|PASSWORD|PASSWD|TOKEN|PRIVATE|API_KEY|CREDENTIAL)", re.I)


def test_interpreter_matches_python_version_file() -> None:
    pinned = (REPO_ROOT / ".python-version").read_text(encoding="utf-8").strip()
    running = f"{sys.version_info.major}.{sys.version_info.minor}"
    assert running == pinned, f"Python {running} em uso; o repositório fixa {pinned}"


def test_requires_python_matches_python_version_file() -> None:
    pinned = (REPO_ROOT / ".python-version").read_text(encoding="utf-8").strip()
    project = tomllib.loads((BACKEND_DIR / "pyproject.toml").read_text(encoding="utf-8"))
    assert project["project"]["requires-python"] == f">={pinned},<3.{int(pinned.split('.')[1]) + 1}"


def test_lockfile_is_versioned_alongside_project() -> None:
    assert (BACKEND_DIR / "uv.lock").is_file()


def test_env_example_has_no_secret_values() -> None:
    offending = []
    for line in (REPO_ROOT / ".env.example").read_text(encoding="utf-8").splitlines():
        stripped = line.strip()
        if not stripped or stripped.startswith("#") or "=" not in stripped:
            continue
        name, _, value = stripped.partition("=")
        if SENSITIVE_NAME.search(name) and value.strip():
            offending.append(name.strip())
    assert offending == [], f"Variáveis sensíveis com valor em .env.example: {offending}"
