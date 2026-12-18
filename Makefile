# HidrovIA — atalhos de desenvolvimento.
# Os alvos crescem a cada entrega da Fase 1. Requisitos e comandos equivalentes sem `make`:
# docs/runbooks/ambiente-local.md
#
# As receitas usam apenas `uv` e `echo`, para funcionar tanto em sh quanto no cmd do Windows.

UV ?= uv
BACKEND := backend

.DEFAULT_GOAL := help

.PHONY: help sync lock-check lint format typecheck test check up down

help:
	@echo Alvos disponiveis:
	@echo   make sync        Instala o ambiente do backend exatamente como no uv.lock
	@echo   make lock-check  Falha se o uv.lock estiver desatualizado em relacao ao pyproject.toml
	@echo   make lint        Ruff: lint e verificacao de formatacao
	@echo   make format      Ruff: aplica a formatacao
	@echo   make typecheck   mypy em modo estrito
	@echo   make test        pytest
	@echo   make check       lock-check, lint, typecheck e test
	@echo   make up / down   Ambiente com Docker Compose - disponivel a partir da E2

sync:
	$(UV) sync --locked --directory $(BACKEND)

lock-check:
	$(UV) lock --check --directory $(BACKEND)

lint:
	$(UV) run --locked --directory $(BACKEND) ruff check .
	$(UV) run --locked --directory $(BACKEND) ruff format --check .

format:
	$(UV) run --locked --directory $(BACKEND) ruff format .

typecheck:
	$(UV) run --locked --directory $(BACKEND) mypy

test:
	$(UV) run --locked --directory $(BACKEND) pytest

check: lock-check lint typecheck test

up down:
	@echo O docker-compose.yml ainda nao existe: o alvo $@ passa a funcionar na E2.
	@exit 1
