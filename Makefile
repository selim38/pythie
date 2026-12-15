# Raccourcis pour les commandes courantes. « make » sans argument affiche l'aide.
.DEFAULT_GOAL := help

.PHONY: help test lint check

help: ## Affiche cette aide
	@grep -E '^[a-z-]+:.*## ' $(MAKEFILE_LIST) | awk -F':.*## ' '{printf "  make %-8s %s\n", $$1, $$2}'

test: ## Tests
	uv run pytest

lint: ## Format, lint et typage strict
	uv run ruff format --check .
	uv run ruff check .
	uv run mypy

check: lint test ## Ce que la CI exécute
