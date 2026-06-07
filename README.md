# SignalForge Aegis

SignalForge Aegis is a local-first Frontier World Model OS and agent harness lab. It turns AI/developer digests into ranked signal graphs, blueprints, and experiment cards, then runs those experiments through brokered tools, sandboxed execution, source-backed retrieval, lifecycle memory, and evals.

The project is in bootstrap. The repository currently provides the scaffold, contracts, docs, CLI/API shells, safety defaults, and validation gates for the architecture described in `signalforge-aegis.md`.

## Core Loop

```text
digests
  -> staged corpus
  -> agentic retrieval
  -> signal graph
  -> blueprints
  -> experiment cards
  -> validator-gated DAGs
  -> MCP-style broker + sandbox
  -> evals, traces, reports
  -> signal lifecycle + watchlist updates
```

## Backbone Techniques

- EXSEARCH-style retrieval trajectories
- ReaLM-Retrieve uncertainty-triggered retrieval
- Predictive prefetching for retrieval latency
- Context Budget Manager and separate working/episodic/semantic memory
- Signal lifecycle state: `fresh`, `validated`, `instantiated`, `confirmed`, `challenged`, `evolved`, `archived`
- Validator-gated DAG execution with externally grounded correction loops
- Stateless MCP-style broker with MCP-2, MCP-5, MCP-7, and MCP-11 controls
- Promptfoo, Phoenix, DuckDB, and pytest evaluation spine

The source-backed implementation contract lives in `docs/source-backed-implementation-guide.md`.

## Requirements

- macOS on Apple Silicon
- Python 3.13+
- uv
- Node 26+
- npm
- Ollama
- Docker + Colima for sandboxed services
- ripgrep, fd, jq, DuckDB

Install the base tools:

```bash
brew install git node uv jq ripgrep fd duckdb ollama docker colima
```

## Setup

```bash
make setup
make coordination-check
make lint
make test
make eval
```

Heavyweight steps are separate:

```bash
make services-up
make models
```

## CLI

```bash
uv run sfag-cli doctor
uv run sfag-cli watchlist
```

## Project Structure

```text
apps/cli/sfag/          Typer CLI
apps/api/app/           FastAPI job router shell
apps/web/               Streamlit dashboard shell
packages/ingestion/     digest parsing and staging
packages/signals/       extraction and ranking contracts
packages/signal_lifecycle/
                         lifecycle store contracts
packages/blueprints/    blueprint and experiment-card contracts
packages/orchestrator/  validator-gated DAG contracts
packages/retrieval/     agentic retrieval policy contracts
packages/context/       context budget manager
packages/broker/        policy, registry, task handle contracts
packages/sandbox/       sandbox result contracts
packages/evals/         scorecard contracts
packages/observability/ trace context contracts
configs/                TOML and Promptfoo configs
docs/                   implementation and governance docs
tests/                  unit, integration, and golden tests
```

## Canonical Docs

- `signalforge-aegis.md`: product and architecture source
- `docs/implementation-plan.md`: implementation single source of truth
- `docs/source-backed-implementation-guide.md`: public-source-backed technique guide
- `AGENTS.md` and `CLAUDE.md`: agent working instructions
- `docs/blockers.md`, `docs/deviations.md`, `docs/recommendations-backlog.md`: governance logs

## Public Data Safety

The repo is configured to ignore local secrets, private agent configs, raw corpora, generated artifacts, local run data, Promptfoo state, model caches, and database files. Keep public examples small and synthetic.

## License

Apache License 2.0. This is recommended for this project because it is permissive like MIT while also providing an explicit patent grant, which is useful for agent frameworks, tool orchestration, retrieval systems, and evaluation infrastructure.
