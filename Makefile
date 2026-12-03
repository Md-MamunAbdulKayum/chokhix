# Chokhix developer tasks.
# Targets skip gracefully with a message when a component is not scaffolded yet.

SHELL := /bin/bash
.DEFAULT_GOAL := help

API_DIR ?= services/api
WEB_DIR ?= apps/web

.PHONY: help
help: ## Show this help
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) \
		| sort \
		| awk 'BEGIN {FS = ":.*?## "}; {printf "  \033[36m%-20s\033[0m %s\n", $$1, $$2}'

## ----------------------------------------------------------------------------
## Backend (services/api)
## ----------------------------------------------------------------------------

.PHONY: api-install
api-install: ## Create venv and install the API with dev extras
	@if [ -f $(API_DIR)/pyproject.toml ]; then \
		cd $(API_DIR) && python -m venv .venv && . .venv/bin/activate && \
		pip install -e ".[dev]"; \
	else echo "$(API_DIR) not scaffolded yet; skipping."; fi

.PHONY: api-run
api-run: ## Run the API locally with autoreload (127.0.0.1:8080)
	cd $(API_DIR) && uvicorn app.main:app --reload

.PHONY: api-test
api-test: ## Run backend tests
	@if [ -f $(API_DIR)/pyproject.toml ]; then \
		cd $(API_DIR) && pytest -q; \
	else echo "$(API_DIR) not scaffolded yet; skipping."; fi

.PHONY: api-lint
api-lint: ## Lint/format-check the backend
	@if [ -f $(API_DIR)/pyproject.toml ]; then \
		cd $(API_DIR) && ruff check . && ruff format --check .; \
	else echo "$(API_DIR) not scaffolded yet; skipping."; fi

## ----------------------------------------------------------------------------
## Frontend (apps/web)
## ----------------------------------------------------------------------------

.PHONY: web
web: ## Install, lint, and test the web app
	@if [ -f $(WEB_DIR)/package.json ]; then \
		cd $(WEB_DIR) && npm ci && npm run lint --if-present && npm test --if-present; \
	else echo "$(WEB_DIR) not scaffolded yet; skipping."; fi

## ----------------------------------------------------------------------------
## Aggregate
## ----------------------------------------------------------------------------

.PHONY: lint
lint: api-lint ## Run available linters

.PHONY: test
test: api-test web ## Run available test suites

.PHONY: check
check: lint test ## Run all available checks

## ----------------------------------------------------------------------------
## Local stack (Docker Compose)
## ----------------------------------------------------------------------------

.PHONY: up
up: ## Start the local stack
	docker compose up -d --build

.PHONY: down
down: ## Stop the local stack
	docker compose down

.PHONY: logs
logs: ## Tail local stack logs
	docker compose logs -f
