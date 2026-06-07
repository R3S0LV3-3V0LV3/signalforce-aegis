.DEFAULT_GOAL := help

PYTHON ?= python3.13
UV ?= uv
NPM ?= npm

.PHONY: help setup verify-tools venv install npm-install test lint format services-up models ingest index signals signals-lifecycle blueprint experiment eval ui report watchlist status coordination-check handoff clean demo

help:
	@printf "SignalForge Aegis bootstrap targets:\n"
	@printf "  make setup         Create/update venv, install Python and JS deps\n"
	@printf "  make test          Run pytest\n"
	@printf "  make lint          Run ruff checks\n"
	@printf "  make services-up   Start local observability services\n"
	@printf "  make models        Pull configured Ollama models\n"
	@printf "  make status        Validate and print coordination status\n"

setup: verify-tools venv install npm-install
	@$(UV) run sfag-cli doctor

verify-tools:
	@command -v git >/dev/null || { echo "missing: git"; exit 1; }
	@command -v node >/dev/null || { echo "missing: node"; exit 1; }
	@command -v $(UV) >/dev/null || { echo "missing: uv"; exit 1; }
	@command -v jq >/dev/null || { echo "missing: jq"; exit 1; }
	@command -v rg >/dev/null || { echo "missing: ripgrep"; exit 1; }
	@command -v fd >/dev/null || { echo "missing: fd"; exit 1; }
	@command -v duckdb >/dev/null || { echo "missing: duckdb"; exit 1; }
	@command -v ollama >/dev/null || { echo "missing: ollama"; exit 1; }
	@command -v docker >/dev/null || { echo "missing: docker"; exit 1; }
	@command -v colima >/dev/null || { echo "missing: colima"; exit 1; }

venv:
	@if [ -x .venv/bin/python ]; then \
		VERSION=$$(.venv/bin/python -c 'import sys; print(f"{sys.version_info.major}.{sys.version_info.minor}")'); \
	else \
		VERSION=""; \
	fi; \
	if [ "$$VERSION" != "3.13" ]; then \
		$(UV) venv --python $(PYTHON) --clear; \
	fi

install:
	@$(UV) sync --dev

npm-install:
	@$(NPM) install

test:
	@$(UV) run pytest -v

lint:
	@$(UV) run ruff check .

format:
	@$(UV) run ruff format .

services-up:
	@./scripts/services_up.sh

models:
	@./scripts/pull_models.sh

ingest:
	@$(UV) run sfag-cli ingest $(FILE)

index:
	@$(UV) run sfag-cli index

signals:
	@$(UV) run sfag-cli signals

signals-lifecycle:
	@$(UV) run sfag-cli signals-lifecycle

blueprint:
	@$(UV) run sfag-cli blueprint

experiment:
	@$(UV) run sfag-cli experiment $(ID)

eval:
	@$(UV) run pytest tests/golden/ -v
	@$(NPM) run eval

ui:
	@$(UV) run uvicorn app.main:app --app-dir apps/api --reload &
	@$(UV) run streamlit run apps/web/Home.py

report:
	@$(UV) run sfag-cli report

watchlist:
	@$(UV) run sfag-cli watchlist

status: coordination-check
	@$(UV) run python -m json.tool .coordination/status.json

coordination-check:
	@$(UV) run python scripts/coordination_status.py

handoff:
	@printf "Use .coordination/templates/handoff-template.md and write to .coordination/handoffs/<YYYYMMDD-HHMM>-<task-id>.md\n"

clean:
	@find . -type d -name __pycache__ -prune -exec rm -rf {} +
	@find . -type f -name '*.pyc' -delete
	@rm -rf .pytest_cache .ruff_cache *.egg-info

demo:
	@$(UV) run sfag-cli demo $(FILE)
