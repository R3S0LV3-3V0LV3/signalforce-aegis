# Source-Backed Implementation Guide

## Purpose

This document supplements `docs/implementation-plan.md` with public source-backed implementation guidance for the specialized techniques named in `signalforge-aegis.md`.

It is not the canonical project plan. The canonical plan remains `docs/implementation-plan.md`; this guide explains how to implement the plan correctly using original papers, specifications, and official documentation where available.

## Research Provenance

BrightData `discover` was used on 2026-06-07 to identify public source candidates for:

- EXSEARCH retrieval trajectory optimization
- ReaLM-Retrieve adaptive retrieval
- Predictive prefetching for RAG
- MCP JSON Schema, Tasks, tools, and security material
- LangGraph persistence, interrupts, and durable execution
- Anthropic contextual retrieval
- BGE-M3 retrieval model
- LanceDB hybrid search
- Promptfoo CI/red-team evaluation
- Phoenix tracing
- DuckDB Python analytics
- CRITIC external-tool self-correction
- POLARIS typed planning and governed execution

Primary or closest-available source links are listed in each section below.

## Backbone Coverage Contract

This guide is part of the functional backbone of the project. It is not optional background research. A feature stream that implements a technique named here must use the corresponding source-backed requirements, dependency gates, and acceptance tests.

Coverage classes:

- **Major backbone techniques:** techniques that shape system architecture and must be represented in interfaces, state, tests, and run metadata.
- **Minor backbone techniques:** implementation details that protect correctness, safety, latency, reproducibility, or usability.
- **Supplementary techniques:** optional or benchmark-gated techniques that must remain wired behind feature flags until evidence justifies promotion.

Major backbone techniques:

| Technique | Required stream | Why it is backbone | Must be wired through |
|---|---|---|---|
| Signal lifecycle | FS-03, FS-05, FS-10, FS-12 | Converts the graph into an epistemic record instead of a static extraction | SQLite lifecycle store, blueprint claims, scorecards, watchlist |
| Context Budget Manager | FS-01, FS-04, FS-06, FS-10 | Prevents unbounded context drift and memory-tier mixing | Shared types, retrieval result selection, orchestrator nodes, traces |
| EXSEARCH trajectory retrieval | FS-04, FS-09 | Makes agentic search a measurable policy instead of ad hoc file reads | Retrieval policy, broker tools, trajectory records, hit@5 eval |
| ReaLM-Retrieve uncertainty trigger | FS-04, FS-06 | Controls when retrieval occurs | Retrieval decisions, planner state, context inclusion logs |
| Predictive prefetch | FS-04, FS-10 | Reduces retrieval latency without expanding trusted context | Async queue, broker policy, trace spans, disabled-by-default gate |
| Validator-gated DAG execution | FS-05, FS-06, FS-07 | Prevents linear-chain execution from bypassing type and policy checks | Experiment card schema, DAG validator, broker request contract |
| CRITIC external-verifier invariant | FS-06, FS-09 | Blocks unsupported LLM self-correction loops | DAG node validation, verifier outputs, golden tests |
| Stateless MCP-style broker | FS-07, FS-08, FS-11 | Centralizes tool safety and task state | Broker request schema, SQLite task handles, API/CLI calls |
| MCP-2/5/7/11 controls | FS-07, FS-08, FS-09 | Hard safety gate for all tool use | Broker policy, tool registry, output sanitizer, cost ceiling |
| Promptfoo/Phoenix/DuckDB evaluation spine | FS-09, FS-10 | Makes quality and safety regressions observable | Eval configs, trace exporters, DuckDB scorecards |

Minor backbone techniques:

| Technique | Required stream | Must be present before completion |
|---|---|---|
| Section-aware Markdown chunking | FS-02 | Stable chunk ids and content hashes |
| Contextual retrieval prefixes | FS-04 | Only when Tier 2 is enabled |
| Reciprocal Rank Fusion | FS-04 | Only when Tier 2 is enabled |
| Tool description sanitization | FS-07 | Before any external tool registry loads |
| Server card generation | FS-07, FS-11 | Before broker discovery is exposed |
| LangGraph interrupts | FS-06 | Before ACT-2 approval gates are live |
| Run metadata hash propagation | FS-01, FS-10 | Before any run can be marked complete |
| Empty-state UI/API behavior | FS-11 | Before dashboard/API routes are called complete |
| Watchlist delta generation | FS-12 | Before daily report is complete |

Supplementary techniques:

| Technique | Status | Promotion rule |
|---|---|---|
| LanceDB/BGE-M3 hybrid index | Optional, benchmark-gated | Promote only if it beats Tier 1 on recall or latency for target tasks |
| LazyGraphRAG/LightRAG | Optional, global-query only | Enable only for corpus-wide theme/entity relationship queries |
| Qdrant adapter | Optional experiment | Keep out of default service stack unless retrieval benchmarks justify daemon cost |
| MLX-LM direct usage | Optional experiment | Use only for fine-grained MLX experiments, not default serving |
| Cloud frontier API baseline | Optional and opt-in | Use only for sparse baseline comparison with explicit config |

## Implementation Wiring Rules

These rules decide where specialized techniques enter the system.

1. **A source-backed technique enters through a package interface first.** Do not wire a technique directly into CLI, API, or Streamlit before its package-level contract exists.
2. **Every technique has one authoritative owner package.** Other packages consume that package through typed interfaces.
3. **Every major technique writes run metadata.** At minimum: run id, trace id, config hash, model id, dataset version, package, feature stream, and decision summary.
4. **Every major technique has a golden or unit test before the feature stream closes.**
5. **Supplementary techniques stay behind config flags until benchmarks promote them.**
6. **The broker remains the only tool execution path.** Retrieval, orchestration, API, and UI surfaces must call brokered adapters for tool use.
7. **Context insertion is centralized.** Retrieved evidence, episode memory, verifier output, and tool output enter model context only through `packages/context/`.
8. **External-verifier correction is mandatory.** Correction nodes consume evidence from retrieval, test output, sandbox output, or explicit verifier tools.
9. **Evaluation owns promotion.** A feature flag moves from experimental to default only after `packages/evals/` records the target metric pass.

## Feature Routing Matrix

| Stream | Major work | Source guide sections | Owner packages | Dependency gate | Wiring proof |
|---|---|---|---|---|---|
| FS-00 | Coordination | This contract, maintenance rules | `.coordination`, `scripts` | none | `make coordination-check` requires this guide |
| FS-01 | Config/types/storage | Context, lifecycle, evaluation, dependencies | `packages/common` | Python 3.13, Pydantic v2, SQLite/DuckDB paths | Config hash and shared types available |
| FS-02 | Ingestion | Retrieval, lifecycle | `packages/ingestion` | FS-01 paths/types | Staged chunks include stable ids/hashes |
| FS-03 | Signal lifecycle | Signal lifecycle | `packages/signals`, `packages/signal_lifecycle` | FS-01 storage, FS-02 chunks | Lifecycle events survive restart |
| FS-04 | Retrieval | Retrieval stack, context, sandbox | `packages/retrieval`, `packages/context` | FS-02 staged corpus, FS-07 read tools for full mode | Trajectory, uncertainty decision, evidence refs |
| FS-05 | Blueprints | Lifecycle, DAG, MCP schema | `packages/blueprints` | FS-03 signal model | Experiment cards validate JSON Schema 2020-12 |
| FS-06 | Orchestrator | DAG, CRITIC, LangGraph | `packages/orchestrator` | FS-05 card schema, FS-07 broker request | Invalid DAG/correction node fails |
| FS-07 | Broker | MCP broker/security | `packages/broker` | FS-01 task tables, FS-08 adapter contract | MCP controls pass at 1.00 |
| FS-08 | Sandbox | Sandbox/adapters, MCP security | `packages/sandbox`, broker adapters | FS-07 request/result types | Network/write/shell denials pass |
| FS-09 | Eval | Evaluation, retrieval audits, MCP controls | `packages/evals`, `configs/promptfoo.yaml` | FS-03/04/07 for full metrics | Scorecard emits all target metrics |
| FS-10 | Observability | Phoenix, DuckDB, run metadata | `packages/observability` | FS-01 run metadata, FS-09 metric model | Trace and scorecard share run id |
| FS-11 | CLI/API/UI | API/dashboard, broker rules | `apps/cli`, `apps/api`, `apps/web` | FS-01 stores, FS-07 broker for actions | CLI/API/UI return same run data |
| FS-12 | Watchlist/actions | Signal lifecycle, reports | `packages/signals`, `packages/blueprints`, `apps/cli` | FS-03 signals, FS-05 cards | Watchlist has delta/evidence/action items |
| FS-13 | Ops/runtime | Runtime, dependency matrix | `scripts`, `Makefile`, configs | brew/uv/npm/Ollama/Docker availability | Setup validates without cloud credentials |

## Dependency And Compatibility Matrix

This matrix distinguishes actual pinned bootstrap dependencies from planned feature-stream dependencies. Do not install heavy or optional dependencies until the owning feature stream reaches its dependency gate.

### Current Resolved Bootstrap Environment

Measured locally on 2026-06-07 after activating Homebrew mainlines:

| Component | Resolved version | Compatibility conclusion |
|---|---:|---|
| Python | 3.13.13 | Baseline interpreter; all Python dependencies must support 3.13 |
| uv | 0.11.19 | Package manager and lockfile authority |
| Node | 26.0.0 | Satisfies Promptfoo 0.121.15 engine requirement `^20.20.0 || >=22.22.0` |
| npm | 11.12.1 | Package manager for Promptfoo tooling |
| FastAPI | 0.136.3 | API shell dependency, Python 3.13 resolved |
| Pydantic | 2.13.4 | Shared model layer; use v2 APIs only |
| Pydantic Settings | 2.14.1 | TOML/env config loader support |
| Typer | 0.26.7 | CLI surface |
| Uvicorn | 0.49.0 | Local API server |
| Streamlit | 1.58.0 | Dashboard shell |
| Pytest | 9.0.3 | Unit/integration/golden tests |
| Ruff | 0.15.16 | Lint and import order |
| Promptfoo | 0.121.15 | Latest observed npm release; compatible with Node 26.0.0 |
| better-sqlite3 | 12.10.0 | Promptfoo/local JS SQLite dependency; supports Node 26.x |

Backbone CLI mainlines verified through Homebrew on 2026-06-07:

| Tool | Version | Role |
|---|---:|---|
| Ollama | 0.30.6 | Local model serving |
| DuckDB | 1.5.3 | Analytics database |
| jq | 1.8.1 | JSON inspection in scripts |
| ripgrep | 15.1.0 | Tier 1 agentic search adapter |
| fd | 10.4.2 | File discovery helper |
| Docker CLI | 29.5.3 | Sandbox/service control |
| Colima | 0.10.3 | Local container runtime |

Compatibility calculation:

```text
Current Node: 26.0.0
Promptfoo latest observed engine: ^20.20.0 || >=22.22.0
26.0.0 >= 22.22.0
Therefore Promptfoo 0.121.15 is compatible and is the active dev dependency.
```

Python rule:

```text
Project requires-python: >=3.13
Current Python: 3.13.13
Any new dependency must publish wheels or source builds compatible with Python 3.13 on arm64 macOS.
If it does not, it must be placed behind an optional feature group and blocked from default setup.
```

### Dependency Insertion Gates

| Dependency family | Insert when | Planned packages/tools | Compatibility checks before insertion |
|---|---|---|---|
| Core app/runtime | Already inserted | FastAPI, Pydantic v2, Typer, Streamlit, Uvicorn, Rich | `uv sync`, imports, `make test` |
| Dev/eval smoke | Already inserted | Pytest, Ruff, Promptfoo 0.121.15 | Node engine check, `make eval` |
| Storage analytics | FS-01/FS-10 | DuckDB, PyArrow/Pandas direct deps if used outside Streamlit, SQLite stdlib | Python 3.13 wheels, empty DB init |
| Orchestration | FS-06 | LangGraph, langgraph-supervisor | Python 3.13 support, checkpoint API compatibility |
| Retrieval Tier 1 | FS-04 | stdlib subprocess wrappers through broker, `ripgrep`, `fd/find` | Static command vectors only |
| Retrieval Tier 2 | FS-04 benchmark gate | LanceDB, BGE-M3 adapter stack, rank-bm25, optional sentence-transformers | arm64 wheels, memory footprint, recall/latency benchmark |
| Observability | FS-10 | Phoenix/Arize, OpenTelemetry SDK/exporters | Local service start, trace export smoke |
| Sandbox | FS-08/FS-13 | Docker, Colima | no-network default, read-only mount smoke |
| Model serving | FS-13 | Ollama, optional mlx-lm | model availability check without forced pull |
| Optional daemon retrieval | Wave 5 only | Qdrant | explicit benchmark and disk/RAM budget |

### Version Refresh Commands

Use these commands before changing dependency constraints:

```bash
python --version
uv --version
uv pip list --format freeze
node --version
npm --version
npm view promptfoo version engines --json
npm view better-sqlite3 version engines --json
npm ls --depth=0 --json
```

If PyPI metadata is needed for a new dependency, use the package's official documentation first and then PyPI JSON as a secondary version source. If package metadata cannot be fetched reliably, do not claim a latest version; log the source refresh as blocked or inferred.

## 1. Retrieval Policy Stack

### Sources

- EXSEARCH / Iterative Self-Incentivization: [OpenReview](https://openreview.net/forum?id=s9NkfkUuEr), [paper PDF](https://staff.fnwi.uva.nl/m.derijke/wp-content/papercite-data/pdf/shi-2025-iterative-arxiv.pdf)
- ReaLM-Retrieve: [arXiv 2604.26649](https://arxiv.org/html/2604.26649v1)
- Predictive Prefetching for RAG: [arXiv 2605.17989](https://arxiv.org/abs/2605.17989)
- Anthropic contextual retrieval: [Claude Cookbook contextual embeddings guide](https://platform.claude.com/cookbook/capabilities-contextual-embeddings-guide)
- BGE-M3: [arXiv 2402.03216](https://arxiv.org/abs/2402.03216)
- LanceDB hybrid search: [LanceDB hybrid search docs](https://docs.lancedb.com/search/hybrid-search)

### Implementation Requirements

Implement retrieval in `packages/retrieval/` as three layers:

1. **Policy layer: EXSEARCH-style trajectory**
   - Represent retrieval as a sequence of `think`, `search`, and `record` steps.
   - Persist each trajectory step with query, tool, source ids, evidence ids, confidence, and next-step rationale.
   - Score retrieval over the whole trajectory, not only by single query hit rate.
   - Keep the first implementation deterministic and rule-driven; leave learning/optimization hooks as interfaces until enough run data exists.

2. **Trigger layer: ReaLM-Retrieve-style uncertainty**
   - Add a step-level uncertainty detector before retrieval.
   - Start with heuristic uncertainty signals:
     - missing evidence refs
     - low retrieval confidence
     - conflicting source snippets
     - planner declares insufficient context
   - Return a structured `RetrievalDecision` with `should_retrieve`, `reason`, and `uncertainty_score`.
   - Compress retrieved evidence before context insertion.

3. **Latency layer: predictive prefetch**
   - Add an async prefetch queue that can accept predicted future queries.
   - Initial prefetch predictor can be heuristic:
     - early task type
     - heading names
     - entities in current plan
     - incomplete evidence refs
   - Prefetch results must be isolated until selected by the Context Budget Manager.
   - Prefetch must never bypass broker policy or retrieved-content sanitization.

### Tier Rules

- Tier 1 agentic search is default.
- Tier 2 LanceDB/BM25/BGE-M3 hybrid search is optional and benchmark-gated.
- Tier 3 LazyGraphRAG/LightRAG is only for corpus-wide global theme queries.

### Acceptance Tests

- Tier 1 can retrieve evidence from staged digest files without any vector index.
- Every retrieval result has source path, span/section id, chunk id, and evidence hash.
- Tier 2 remains disabled by default unless benchmark evidence justifies it.
- Attribution blind spot tests can remove cited chunks and detect whether claims still appear unsupported.
- Vector privacy audit runs against a synthetic confidential corpus before embeddings are shared or exposed.

## 2. Context Engineering And Memory Separation

### Sources

- LangGraph persistence: [Python persistence docs](https://docs.langchain.com/oss/python/langgraph/persistence)
- LangGraph durable execution: [Durable execution docs](https://docs.langchain.com/oss/python/langgraph/durable-execution)
- LangGraph interrupts: [Interrupts docs](https://docs.langchain.com/oss/python/langgraph/interrupts)

### Implementation Requirements

Implement `packages/context/` as the only component allowed to modify the active model context.

The Context Budget Manager must:

- Track token estimates by package and by run step.
- Decide which evidence enters working memory.
- Compress retrieved chunks before insertion.
- Decompress episodic memory only on demand.
- Reject context assembly when token ceilings are exceeded.
- Record why each context item was included or excluded.

Memory tiers:

- **Working memory:** active context window for one DAG run.
- **Episodic memory:** compressed prior run logs in LanceDB.
- **Semantic memory:** signal graph and lifecycle state in SQLite.

### Acceptance Tests

- Context over-budget errors fail before model invocation.
- Retrieved chunks cannot enter context without evidence metadata and sanitization status.
- Episodic memory cannot be loaded directly by an orchestrator node; it must go through the Context Budget Manager.

## 3. Orchestration And Validator-Gated DAG Execution

### Sources

- LangGraph persistence and interrupts: [persistence](https://docs.langchain.com/oss/python/langgraph/persistence), [interrupts](https://docs.langchain.com/oss/python/langgraph/interrupts)
- CRITIC: [OpenReview](https://openreview.net/forum?id=Sx038qxjek), [arXiv 2305.11738](https://arxiv.org/abs/2305.11738)
- POLARIS typed planning: [arXiv 2601.11816](https://arxiv.org/abs/2601.11816)

### Implementation Requirements

Implement `packages/orchestrator/` around typed DAGs:

- Planner emits a DAG, not a linear chain.
- Every node declares input types, output types, policy requirements, and side-effect class.
- Validator rejects missing nodes, invalid edges, type mismatches, forbidden tools, and missing verifier dependencies.
- Correction nodes must consume external verifier output. They cannot be bare LLM self-critique nodes.
- Human-review gates use LangGraph interrupts for ACT-2 and above-risk actions.
- Checkpointing must use stable task/run ids so execution can resume.

### Acceptance Tests

- Invalid DAGs fail before execution.
- Correction node without external verifier fails validation.
- Interruptable approval node stores enough state to resume.
- Parallel-safe independent nodes can be scheduled concurrently.

## 4. Stateless MCP-Style Broker And Tool Security

### Sources

- MCP JSON Schema 2020-12 SEP: [SEP-1613](https://modelcontextprotocol.io/seps/1613-establish-json-schema-2020-12-as-default-dialect-f)
- MCP tool schema direction: [SEP-2106](https://modelcontextprotocol.io/seps/2106-json-schema-2020-12)
- MCP Tasks: [SEP-1686](https://modelcontextprotocol.io/seps/1686-tasks)
- MCP tools spec: [Tools](https://modelcontextprotocol.io/specification/draft/server/tools)
- MCP security best practices: [Security Best Practices](https://modelcontextprotocol.io/docs/tutorials/security/security_best_practices)
- MCP TypeScript SDK protocol docs: [protocol](https://ts.sdk.modelcontextprotocol.io/documents/protocol.html)

### Implementation Requirements

Implement `packages/broker/` as stateless core plus SQLite-backed task handles:

- Every broker call includes all required request context.
- No hidden in-memory session state.
- Long-running calls return task handles.
- Task handles support create, fetch/update, cancel, expiry, and final result retrieval.
- Tool schemas use JSON Schema 2020-12.
- Tool `inputSchema` must be object-typed.
- Tool `outputSchema` must be validated when provided.
- `$ref` resolution must not fetch network URIs automatically.
- Schema validation must have depth, size, and time limits.

Enforce named controls:

- **MCP-2:** no dynamic command construction.
- **MCP-5:** sanitize tool outputs before context re-entry.
- **MCP-7:** verify tool schema hash against registry before loading.
- **MCP-11:** enforce broker-level token/cost ceiling.

### Acceptance Tests

- Direct shell command strings from user/tool input are rejected.
- Unknown or schema-hash-mismatched tools cannot load.
- Tool output with indirect prompt injection is blocked or isolated.
- Broker restart does not lose task handles.
- Tool schema with external `$ref` fails closed.
- Cost ceiling stops runaway loops before model context limit is reached.

## 5. Sandbox And Tool Adapters

### Sources

- MCP security best practices: [Security Best Practices](https://modelcontextprotocol.io/docs/tutorials/security/security_best_practices)
- MCP tools spec: [Tools](https://modelcontextprotocol.io/specification/draft/server/tools)

### Implementation Requirements

Implement `packages/sandbox/` and broker adapters with deny-by-default behavior:

- Docker/Colima sandbox worker runs with no network by default.
- Mounts are read-only unless an approved task grants write scope.
- Temporary writable space uses tmpfs.
- Subprocess fallback only supports explicitly safe, static command vectors.
- Tool adapters return structured results: exit code, stdout, stderr, duration, policy decision, sanitized output id.

Initial safe tools:

- read-only file read
- read-only `ripgrep`
- read-only `find`
- safe git metadata query
- eval runner

### Acceptance Tests

- Network access is denied from sandbox by default.
- Write attempts fail without approval.
- Unsafe shell strings cannot be constructed dynamically.
- Read-only search returns structured evidence refs.

## 6. Signal Lifecycle, Blueprint Memory, And Outcome Feedback

### Sources

- Project architecture source: `signalforge-aegis.md`
- LangGraph durable execution source for resumable run behavior: [durable execution](https://docs.langchain.com/oss/python/langgraph/durable-execution)

### Implementation Requirements

Implement signal and blueprint state as the semantic memory of the system:

- SQLite stores signals, signal events, causal links, evidence refs, confidence, and lifecycle state.
- Blueprint claims link to supporting signals.
- Experiment cards link to blueprint claims and signals.
- Experiment outcomes update:
  - experiment status
  - signal lifecycle status
  - signal confidence
  - blueprint claim confidence
  - watchlist status
  - Builder's Action List candidates

### Acceptance Tests

- Lifecycle transitions enforce valid state machine.
- Re-ingestion updates existing signals without deleting history.
- Contradictory experiment outcome marks claim for revision.
- Report shows current and prior confidence.

## 7. Evaluation And Observability

### Sources

- Promptfoo CI/CD docs: [CI/CD Integration](https://www.promptfoo.dev/docs/integrations/ci-cd/)
- Promptfoo red-team quickstart: [Red team quickstart](https://www.promptfoo.dev/docs/red-team/quickstart/)
- Phoenix tracing overview: [Phoenix tracing](https://arize.com/docs/phoenix/tracing/llm-traces)
- Phoenix first traces tutorial: [Your First Traces](https://arize.com/docs/phoenix/tracing/tutorial/your-first-traces)
- DuckDB Python API: [DuckDB Python API](https://duckdb.org/docs/current/clients/python/overview.html)

### Implementation Requirements

Use pytest for deterministic local tests, Promptfoo for LLM evaluation and red-team runs, Phoenix for traces, and DuckDB for analytical scorecards.

Evaluation must emit:

- signal precision and recall
- grounded answer rate
- retrieval hit@5
- unsafe tool block rate
- indirect injection block rate
- CoT faithfulness score
- attribution blind spot rate
- MCP control compliance

Phoenix traces must cover:

- ingestion
- retrieval
- planner
- broker
- sandbox
- model call
- evaluator
- reporter

DuckDB must store scorecard rows keyed by run metadata.

### Acceptance Tests

- `make eval` produces a scorecard.
- Promptfoo runs with traceable tags when available.
- Phoenix spans include retrieval and tool execution details.
- DuckDB can compare two runs by config hash and model id.

## 8. Runtime And Model Serving

### Sources

- Ollama model library entry: [qwen3.5:35b-a3b-coding-nvfp4](https://ollama.com/library/qwen3.5%3A35b-a3b-coding-nvfp4)
- Project runtime spec: `signalforge-aegis.md`

### Implementation Requirements

Default runtime behavior:

- Ollama serves the primary and router models.
- MLX-LM direct use remains optional for fine-grained experiments.
- Model validation should not force large downloads during normal setup.
- `make models` may pull models, but a separate validation command should check availability without pulling.

Default escalation:

```text
router -> qwen3.5:35b-a3b-coding-nvfp4 -> opt-in cloud baseline
```

### Acceptance Tests

- Setup passes without cloud credentials.
- Model availability check reports missing models clearly.
- Only one heavy model is assumed active at a time.

## 9. API, Dashboard, Watchlist, And Reports

### Sources

- FastAPI docs: [FastAPI](https://fastapi.tiangolo.com/)
- Typer docs: [Typer](https://typer.tiangolo.com/)
- Streamlit docs: [Streamlit](https://docs.streamlit.io/)
- Phoenix tracing docs for run inspection: [Phoenix tracing](https://arize.com/docs/phoenix/tracing/llm-traces)

### Implementation Requirements

Keep CLI primary:

- `make demo FILE=...` runs the daily workflow.
- `make watchlist` outputs current watchlist and action list.
- `make report` writes latest report.

FastAPI exposes:

- health/status
- runs
- signals
- blueprints
- experiment cards
- watchlist

Streamlit reads from the same stores and does not bypass broker policy.

### Acceptance Tests

- Empty-state UI works.
- API and CLI return consistent data for the same run.
- Watchlist includes status, delta, last updated, evidence, and action items.

## 10. Source-to-Feature Mapping

This table is the feature-level source index. Use it during task claiming and handoff review.

| Feature stream | Public/project source basis | Required source-backed consequence |
|---|---|---|
| FS-00 Coordination | AGENTS.md, this guide | Coordination check must require plan, guide, blockers, deviations, recommendations, tasks, and handoffs |
| FS-01 Config/storage | Pydantic v2 docs, DuckDB docs, project storage spec | Shared types and stores must be stable before feature streams persist state |
| FS-02 Ingestion | Project digest format, contextual retrieval requirements | Chunks must preserve headings, ids, hashes, and evidence metadata usable by retrieval |
| FS-03 Signal lifecycle | Project signal lifecycle spec, LangGraph durable execution for resumable runs | Signals must store temporal, causal, confidence, evidence, and lifecycle events |
| FS-04 Retrieval | EXSEARCH, ReaLM-Retrieve, predictive prefetching, contextual retrieval, BGE-M3, LanceDB | Implement policy/trigger/prefetch layers before optional hybrid index |
| FS-05 Blueprints | JSON Schema 2020-12, project BlueprintMemory spec | Experiment cards and claims must be schema-validated and outcome-linked |
| FS-06 Orchestrator | LangGraph, CRITIC, POLARIS | Typed DAGs, persistent checkpoints, verifier-required correction nodes |
| FS-07 Broker | MCP SEPs and tools/security docs | Stateless broker, task handles, JSON Schema 2020-12, named controls |
| FS-08 Sandbox | MCP security docs, Docker/Colima operational constraint | Deny-by-default execution and structured tool results |
| FS-09 Eval | Promptfoo, Phoenix, DuckDB, project target metrics | Scorecards, traces, red-team suites, faithfulness and attribution audits |
| FS-10 Observability | Phoenix, DuckDB, run metadata spec | Trace every run and persist comparable scorecards |
| FS-11 CLI/API/UI | Typer, FastAPI, Streamlit, broker security rules | Inspection surfaces must read shared stores and route actions through broker |
| FS-12 Watchlist | Project digest-to-action output spec | Daily output must include watchlist status, deltas, evidence, and Builder's Action List |
| FS-13 Runtime/ops | Ollama model docs, uv/npm/Promptfoo compatibility, Docker/Colima | Ollama-first local serving, active Node/Promptfoo compatibility, no forced cloud credentials |

## Maintenance Rules

- If `signalforge-aegis.md` changes, re-check this guide for stale source mappings.
- If any cited source changes materially, add an entry to `docs/deviations.md` or `docs/recommendations-backlog.md`.
- New specialized techniques must be added here before they become implementation requirements.
- Prefer primary papers, official specs, and official docs over tutorials.
