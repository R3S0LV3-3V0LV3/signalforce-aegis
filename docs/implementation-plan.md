# SignalForge Aegis Implementation Plan

## Control Header

- **Document version:** 0.1.0
- **Last updated:** 2026-06-07
- **Canonical architecture source:** `signalforge-aegis.md`
- **Repository guidance source:** `AGENTS.md`
- **Current phase:** Bootstrap and contracts
- **Current wave:** Wave 0, coordination foundation
- **Gate status:** Bootstrap scaffold exists; full implementation gates are pending
- **Active blockers source:** `docs/blockers.md`
- **Deviation source:** `docs/deviations.md`
- **Recommendations source:** `docs/recommendations-backlog.md`
- **Source-backed implementation guide:** `docs/source-backed-implementation-guide.md`

This document is the implementation single source of truth. `signalforge-aegis.md` remains the product and architecture specification. If the architecture changes materially, this document must be recomputed.

### Recompute Triggers

- Major update to `signalforge-aegis.md`
- Major update to `docs/source-backed-implementation-guide.md`
- Model/runtime strategy change
- MCP spec change affecting broker design
- Storage architecture change
- New required evaluation target
- Change to multi-agent coordination protocol
- Any blocker marked `critical`
- Any accepted deviation that changes feature ordering, interfaces, or gates

## Project Objectives

Build SignalForge Aegis as a local-first Frontier World Model OS and Agent Harness Lab.

The finished system must:

- Ingest AI/developer digest corpora and preserve source metadata.
- Extract ranked signals into a structured, temporal, causal signal graph.
- Track every signal through lifecycle states: `fresh`, `validated`, `instantiated`, `confirmed`, `challenged`, `evolved`, `archived`.
- Compile high-value signals into blueprints and experiment cards.
- Execute experiment cards as validator-gated DAGs, not linear chains.
- Route every tool call through a stateless MCP-style broker.
- Enforce MCP-2, MCP-5, MCP-7, and MCP-11 as hard gates.
- Keep working, episodic, and semantic memory separate.
- Use Tier 1 agentic search before optional Tier 2 hybrid index or Tier 3 GraphRAG.
- Emit Standing Watchlist and Builder's Action List on every meaningful run.
- Evaluate runs through pytest, Promptfoo, Phoenix traces, and scorecards.
- Store run metadata: trace id, config hash, model id, commit SHA, dataset version.
- Remain local-first on Apple Silicon, with cloud endpoints optional and opt-in only.

## Current Baseline

The repo currently has a populated scaffold:

- Typer CLI, FastAPI shell, Streamlit shell
- Package boundaries for ingestion, signals, lifecycle, blueprints, orchestrator, retrieval, context, broker, sandbox, evals, observability, common
- Config files, data/artifact directories, Docker compose shell, scripts, unit/integration/golden tests
- Basic contracts for signal lifecycle, broker policy, DAG validation, context budget, retrieval trigger, blueprint compilation

The scaffold is not the implementation. Most runtime behavior remains to build behind those contracts.

## Source-Backed Implementation Guidance

Implementation details for specialized techniques are maintained in `docs/source-backed-implementation-guide.md`. That guide maps the project features to public primary sources and official documentation for EXSEARCH, ReaLM-Retrieve, predictive prefetching, MCP Tasks and schemas, LangGraph persistence/interrupts, CRITIC, POLARIS, BGE-M3, LanceDB, Promptfoo, Phoenix, DuckDB, Ollama, Typer, FastAPI, and Streamlit.

Before implementing any specialized technique, read the relevant section of that guide and update it if the public source has changed.

### Functional Backbone Routing

The source-backed guide is mandatory for feature implementation. It defines:

- Major backbone techniques that must shape interfaces, state, tests, and run metadata.
- Minor backbone techniques that must be present before their stream can close.
- Supplementary techniques that stay behind config flags until benchmark evidence promotes them.
- Dependency insertion gates and compatibility calculations.
- A feature routing matrix from FS-00 through FS-13.

Every feature task must name the relevant guide section in its `.coordination/tasks/TASK-*.md` file. Handoffs must state whether the source-backed wiring was implemented, deferred, blocked, or not applicable.

### Dependency Gate Routing

Dependency changes are routed by feature stream rather than installed opportunistically.

| Gate | Applies to | Rule |
|---|---|---|
| Bootstrap dependencies | FS-00/FS-01/FS-11 smoke | Must remain light enough for `make setup`; no model pull, no Docker requirement |
| Python 3.13 compatibility | all Python streams | New dependencies must support Python 3.13 on arm64 macOS before becoming default |
| Node/Promptfoo compatibility | FS-09/FS-13 | Active Node `26.0.0` satisfies Promptfoo `0.121.15` engine requirement `^20.20.0 || >=22.22.0`; keep these validated together |
| Storage analytics | FS-01/FS-10 | Add direct DuckDB/PyArrow/Pandas dependencies only when store/report code imports them directly |
| LangGraph orchestration | FS-06 | Add LangGraph packages only when the DAG executor moves beyond local contracts |
| Tier 2 retrieval | FS-04/FS-09 | Add LanceDB/BGE-M3/rank-bm25 stack only after Tier 1 benchmark baseline exists |
| Observability | FS-10 | Add Phoenix/OpenTelemetry packages when trace export code lands |
| Sandbox/runtime | FS-08/FS-13 | Docker/Colima/Ollama are validated by scripts; setup must still pass without cloud credentials |

### Wiring Proof Routing

No feature stream is complete until its source-backed technique is visible in at least one interface and one gate:

| Technique class | Interface proof | Gate proof |
|---|---|---|
| Retrieval policy | retrieval decision/trajectory models | retrieval tests and hit@5 metric |
| Context management | Context Budget Manager API | over-budget pre-call failure test |
| Signal lifecycle | lifecycle store/events | persisted transition tests |
| Blueprint memory | claim/outcome links | contradictory outcome revision test |
| DAG orchestration | typed DAG validator | invalid DAG and bare correction-node rejection tests |
| MCP broker | broker request/task/tool schema | MCP-2/5/7/11 compliance tests |
| Sandbox | structured adapter results | network/write/shell denial tests |
| Evaluation | scorecard model | `make eval` emits pass/fail metrics |
| Observability | trace/run metadata | report includes trace id/config hash/model/dataset |
| Watchlist | watchlist/action item model | `make watchlist` emits status, delta, evidence, actions |

## Feature Streams

### FS-00: Coordination, Handoff, And Logging System

**Objective:** Make multi-CLI/subagent work safe, resumable, and auditable.

**In scope:** `.coordination/`, handoff docs, task ownership, status validation, blocker/deviation linkage.

**Out of scope:** Building product features.

**Major milestones:**

1. Add coordination directories and templates.
2. Add machine-readable `status.json`.
3. Add `scripts/coordination_status.py`.
4. Add Make targets for status, handoff, and coordination checks.

**Minor milestones:**

- Task template includes owner, file scope, gates, status, blockers.
- Handoff template includes changed files, commands, tests, deviations, recommendations.
- Status check fails on invalid JSON, missing required docs, invalid task states, malformed handoffs.

**Required interfaces:** JSON status file and Markdown templates.

**Static components:** `docs/handoff-protocol.md`, `.coordination/tasks/README.md`, templates.

**Moving components:** task status, handoff files, current owner map.

**Data/state touched:** `.coordination/status.json`.

**Blockers:** none.

**Strict gates:** `make coordination-check` must pass before parallel work begins.

**Parallelization:** single-owner only until this stream is complete.

**Acceptance criteria:** another CLI can inspect status, claim a task, complete a handoff, and know what to run next.

### FS-01: Config, Shared Types, And Storage Contracts

**Objective:** Establish one typed foundation for config and local state.

**In scope:** TOML config loading, shared data models, SQLite migrations, DuckDB init, artifact writers.

**Out of scope:** Business logic for extraction, retrieval, or broker execution.

**Major milestones:**

1. Expand `packages/common` settings for app, model, broker, eval, paths, and feature flags.
2. Add shared types: `RunMetadata`, `EvidenceRef`, `Signal`, `BlueprintClaim`, `ExperimentCard`, `Scorecard`, `TaskHandle`.
3. Add migration runner.
4. Add migrations for runs, signals, signal events, blueprint claims, experiment cards, task handles, watchlist items.
5. Add artifact writer.

**Minor milestones:**

- Config hash changes when any config file changes.
- SQLite creates all required tables from a fresh repo.
- DuckDB analytics file can be initialized with empty scorecard tables.
- Artifact writer creates deterministic paths under `artifacts/` and `runs/`.

**Required interfaces:** `load_settings()`, migration CLI/helper, artifact writer API.

**Static components:** config schemas, migrations.

**Moving components:** SQLite DBs, DuckDB DB, artifact files.

**Blockers:** final shared schema names must be stable before FS-03/FS-05/FS-07.

**Strict gates:** fresh clone can initialize stores without models or Docker.

**Parallelization:** can run with FS-02, FS-07 policy work, and FS-10 eval skeleton.

**Acceptance criteria:** run metadata and local stores are available to all feature streams.

### FS-02: Digest Ingestion And Corpus Staging

**Objective:** Convert digest files into normalized staged corpus records.

**In scope:** Markdown parsing, metadata extraction, section tree, chunking, staged artifacts.

**Out of scope:** LLM signal extraction and embeddings.

**Major milestones:**

1. Implement frontmatter-aware Markdown parser.
2. Implement section-aware chunker.
3. Persist staged corpus as JSONL/Parquet plus normalized Markdown.
4. Make `make ingest FILE=...` write staged artifacts.

**Minor milestones:**

- Preserve source path, content hash, title, headings, section ids, chunk ids.
- Detect duplicate source files by hash.
- Handle empty files, missing files, malformed frontmatter, and large files.

**Required interfaces:** `parse_digest()`, `chunk_document()`, `write_staged_document()`.

**Static components:** chunking config.

**Moving components:** `data/staged/*`.

**Blockers:** FS-01 artifact/store paths should be stable.

**Strict gates:** one real digest can be staged and re-staged idempotently.

**Parallelization:** ingestion agent can work independently after FS-01 path conventions are accepted.

**Acceptance criteria:** staged records are sufficient for Tier 1 search and signal extraction.

### FS-03: Signal Lifecycle And Frontier World Model

**Objective:** Turn extracted signals into a persistent epistemic record.

**In scope:** signal extraction contract, lifecycle store, confidence, events, causal/evidence fields.

**Out of scope:** Full graph visualization and advanced entity resolution.

**Major milestones:**

1. Implement `SignalLifecycleStore` with SQLite persistence.
2. Add status transition enforcement and event log.
3. Add signal confidence model.
4. Add signal map Markdown/JSON export.
5. Wire `make signals` and `make signals-lifecycle`.

**Minor milestones:**

- Invalid transitions fail.
- Re-ingest updates existing signal history instead of replacing it.
- Every signal carries temporal fields, evidence refs, uncertainty, and lifecycle status.

**Required interfaces:** `extract_signals()`, `rank_signals()`, `SignalLifecycleStore`.

**Static components:** lifecycle transition table.

**Moving components:** SQLite signal tables, signal map artifacts.

**Blockers:** FS-01 storage contracts, FS-02 staged documents.

**Strict gates:** lifecycle state survives process restart.

**Parallelization:** can run beside FS-04 retrieval and FS-05 blueprint once shared types are stable.

**Acceptance criteria:** signal graph can be refreshed without losing history.

### FS-04: Retrieval System

**Objective:** Implement Tier 1 agentic search first, then benchmark-gated Tier 2 and Tier 3.

**In scope:** file search tools, retrieval trajectory, uncertainty trigger, prefetch interface, optional hybrid index, audits.

**Out of scope:** Cloud search providers by default.

**Major milestones:**

1. Tier 1 broker-safe search adapters for `ripgrep`, `find`, and file read.
2. EXSEARCH-style think/search/record trajectory object.
3. ReaLM-Retrieve uncertainty trigger.
4. Predictive prefetch queue interface.
5. Optional LanceDB/BM25/BGE-M3 hybrid index.
6. Optional GraphRAG adapter.
7. Attribution blind spot and vector privacy audits.

**Minor milestones:**

- Retrieval traces include query, tool, result ids, source files, confidence.
- Retrieved content is treated as evidence, not instructions.
- Tier 2 index can be rebuilt deterministically.

**Required interfaces:** retrieval request/result, trajectory record, audit result.

**Static components:** retrieval policy config.

**Moving components:** LanceDB index, retrieval traces, audit outputs.

**Blockers:** broker tool adapter contract for safe file reads.

**Strict gates:** Tier 2 cannot become default until it beats Tier 1 on measured tasks.

**Parallelization:** Tier 1 can run before Tier 2; audits can run after retrieval result format stabilizes.

**Acceptance criteria:** retrieval eval reports hit@5, context precision/recall, attribution blind spot rate.

### FS-05: Blueprint Compiler And BlueprintMemory

**Objective:** Convert signals into blueprints and experiment cards with outcome-aware confidence.

**In scope:** blueprint compiler, JSON/Markdown outputs, experiment card schema, BlueprintMemory persistence.

**Out of scope:** Full natural-language longform report quality beyond structured artifacts.

**Major milestones:**

1. Implement blueprint compiler from ranked signals.
2. Validate experiment cards against JSON Schema 2020-12.
3. Persist blueprint claims and linked signal ids.
4. Implement outcome feedback into claim confidence.
5. Emit `artifacts/blueprints/latest.md` and `.json`.

**Minor milestones:**

- Experiment cards include id, title, objective, inputs, outputs, success metric, autonomy tier, linked signals.
- Contradictory outcome flags blueprint section for revision.

**Required interfaces:** `compile_blueprint()`, `BlueprintMemory`, experiment card schema.

**Static components:** blueprint templates and JSON schemas.

**Moving components:** blueprint artifacts, blueprint claim tables.

**Blockers:** FS-03 signal model and FS-01 storage.

**Strict gates:** blueprint output must be reproducible for the same input signals.

**Parallelization:** can work beside FS-06 after experiment card schema is agreed.

**Acceptance criteria:** a blueprint can be regenerated after new digests without losing prior claim history.

### FS-06: Orchestrator And Validator-Gated DAG Execution

**Objective:** Execute experiment cards as typed, policy-validated DAGs.

**In scope:** DAG model, validator, LangGraph wrapper, node contracts, parallel node scheduling.

**Out of scope:** Rich multi-agent supervisor until single-agent graph execution is stable.

**Major milestones:**

1. Define typed DAG schema.
2. Implement validator for nodes, edges, type contracts, policy requirements.
3. Enforce external verifier requirement for correction nodes.
4. Add node types: planner, retriever, verifier, tool executor, judge, reporter.
5. Wire `make experiment ID=...`.

**Minor milestones:**

- DAG validation fails before execution.
- Parallel-safe nodes are tagged.
- Node outputs are stored with trace ids.

**Required interfaces:** `Dag`, `DagNode`, `validate_dag()`, execution result.

**Static components:** node type registry.

**Moving components:** run records, traces.

**Blockers:** FS-05 experiment card schema, FS-07 broker request contract.

**Strict gates:** no correction node may run without external verifier evidence.

**Parallelization:** validator can be built before broker runtime; executor needs broker.

**Acceptance criteria:** one experiment card runs through a valid DAG and emits run metadata.

### FS-07: Stateless MCP Broker And Tasks

**Objective:** Route every tool call through a stateless MCP-style broker.

**In scope:** broker request/response, task handles, schema registry, MCP controls, server card.

**Out of scope:** External MCP marketplace integration.

**Major milestones:**

1. Define stateless broker request shape.
2. Implement SQLite task handle lifecycle: create, update, fetch, cancel, expire.
3. Implement JSON Schema 2020-12 tool schemas.
4. Implement schema hash registry provenance.
5. Implement server card endpoint/artifact.
6. Enforce MCP-2, MCP-5, MCP-7, MCP-11.

**Minor milestones:**

- Cost ceiling checked before each broker call.
- Tool descriptions sanitized before context injection.
- Tool output scanned before context re-entry.
- Task state survives process restart.

**Required interfaces:** broker request/result, task handle, tool definition, policy result.

**Static components:** policy config, schema registry.

**Moving components:** task handles, broker logs.

**Blockers:** FS-01 storage; FS-08 tool execution adapter contracts.

**Strict gates:** direct tool execution from orchestrator is forbidden.

**Parallelization:** policy engine can run parallel with sandbox adapter work.

**Acceptance criteria:** broker red-team tests pass and MCP compliance target is 1.00.

### FS-08: Sandbox And Safe Tool Adapters

**Objective:** Execute tools safely under explicit policy.

**In scope:** Docker/Colima sandbox, subprocess fallback, read-only filesystem, search, safe git metadata, eval runner.

**Out of scope:** Arbitrary write tools and network tools by default.

**Major milestones:**

1. Implement sandbox runner interface.
2. Implement Docker worker with read-only mounts, no network, tmpfs scratch.
3. Implement subprocess dry-run fallback for safe local checks.
4. Implement safe adapters for read-only file search/read, git metadata, eval runner.
5. Add denial tests for shell/write/network.

**Minor milestones:**

- Tool results include stdout, stderr, exit code, duration, policy decision.
- Denied tool calls emit structured denial, not raw exception.

**Required interfaces:** `SandboxResult`, tool adapter request/result.

**Static components:** Docker compose and sandbox config.

**Moving components:** sandbox logs, task outputs.

**Blockers:** FS-07 broker request shape.

**Strict gates:** network disabled by default; writes denied unless explicitly approved.

**Parallelization:** adapter implementations can be split by tool after common interface lands.

**Acceptance criteria:** safe read-only tool works; unsafe commands are blocked.

### FS-09: Evaluation Harness And Golden Suite

**Objective:** Make quality, safety, retrieval, and lifecycle regressions measurable.

**In scope:** pytest, Promptfoo, golden tasks, RAG poisoning, CoT faithfulness, attribution audit, scorecards.

**Out of scope:** Full human labeling platform.

**Major milestones:**

1. Convert the 24 golden task classes from `signalforge-aegis.md` into tests.
2. Add Promptfoo configs for smoke, retrieval, broker safety, groundedness.
3. Add CoT faithfulness comparison harness.
4. Add attribution blind spot zero-out harness.
5. Add RAG poisoning test corpus.
6. Emit scorecards.

**Minor milestones:**

- Every metric has target, actual, pass/fail, and run id.
- Mocked model tests are deterministic.
- Real model tests are marked separately.

**Required interfaces:** scorecard writer, metric result model.

**Static components:** eval configs, golden fixtures.

**Moving components:** scorecards, Promptfoo outputs.

**Blockers:** FS-03, FS-04, FS-07 for full coverage.

**Strict gates:** `make eval` must fail on MCP control failure.

**Parallelization:** smoke/golden scaffolding can run early; advanced evals wait for feature implementations.

**Acceptance criteria:** `make eval` emits a useful pass/fail scorecard.

### FS-10: Observability, Analytics, And Reports

**Objective:** Every run is traceable and comparable.

**In scope:** Phoenix trace export, DuckDB scorecards, reports, run comparison.

**Out of scope:** Hosted observability or multi-user dashboards.

**Major milestones:**

1. Add trace context propagation.
2. Export spans for ingestion, retrieval, planning, broker, sandbox, eval.
3. Store scorecards in DuckDB.
4. Implement `make report`.
5. Emit run report with evidence and metric summary.

**Minor milestones:**

- Reports include trace id, config hash, model id, dataset version.
- Run comparison can diff two configs.

**Required interfaces:** trace exporter, report writer.

**Static components:** report templates.

**Moving components:** traces, DuckDB analytics, reports.

**Blockers:** FS-01 run metadata and FS-09 metric model.

**Strict gates:** no completed experiment without run metadata.

**Parallelization:** report templates can start before trace exporter.

**Acceptance criteria:** latest run report can be read without inspecting raw DB files.

### FS-11: API, Dashboard, And CLI Daily Workflow

**Objective:** Preserve CLI-first operation while exposing inspectable API/UI surfaces.

**In scope:** FastAPI status/jobs/signals/blueprints/experiments/watchlist endpoints, Streamlit views, CLI JSON options.

**Out of scope:** Public hosted product UI.

**Major milestones:**

1. Add FastAPI job and status endpoints.
2. Add signal/blueprint/experiment/watchlist endpoints.
3. Add Streamlit views: Signals, Blueprints, Experiments, Runs, Watchlist.
4. Add CLI output modes where useful.
5. Make `make demo FILE=...` produce the daily workflow output.

**Minor milestones:**

- API reads from same stores as CLI.
- UI never bypasses broker policy for actions.
- Dashboard handles empty state cleanly.

**Required interfaces:** service/repository methods over local stores.

**Static components:** UI layout and endpoint schemas.

**Moving components:** local API server, Streamlit session.

**Blockers:** FS-01 stores and core stream outputs.

**Strict gates:** UI/API do not become alternate execution paths around broker.

**Parallelization:** UI shell can run early; live data views wait for store APIs.

**Acceptance criteria:** user can inspect a full run through CLI, API, and dashboard.

### FS-12: Watchlist And Builder's Action List

**Objective:** Make daily outputs operational, not just archival.

**In scope:** watchlist items, deltas, statuses, action list generation, CLI/report/UI output.

**Out of scope:** Push notifications until triggers/events are implemented.

**Major milestones:**

1. Add watchlist table and item model.
2. Track statuses: watch, adopt, test, hold, deprecated, security-alert.
3. Generate deltas since prior run.
4. Generate 3-5 Builder's Action List items from top signals and unresolved experiments.
5. Wire `make watchlist`.

**Minor milestones:**

- Watchlist stores last updated timestamp and evidence refs.
- Action items link to experiment cards when possible.

**Required interfaces:** watchlist repository, action list generator.

**Static components:** status vocabulary.

**Moving components:** watchlist table, report artifacts.

**Blockers:** FS-03 signals and FS-05 experiment cards.

**Strict gates:** every daily report includes watchlist and action list.

**Parallelization:** status model can start early; generation waits for signal/blueprint data.

**Acceptance criteria:** `make watchlist` gives current statuses, deltas, and concrete actions.

### FS-13: Packaging, Operations, And Local Service Lifecycle

**Objective:** Make the system repeatable on the target Mac.

**In scope:** Make targets, scripts, service startup, model validation, cleanup, docs.

**Out of scope:** Cloud deployment.

**Major milestones:**

1. Harden `make setup`.
2. Add model validation without always pulling huge models.
3. Add service health checks.
4. Add cleanup/prune commands for caches and artifacts.
5. Add first-run documentation.

**Minor milestones:**

- `make services-up` starts Phoenix and sandbox worker.
- `make models` validates configured model names.
- Cleanup preserves stable stores by default.

**Required interfaces:** Make targets and shell scripts.

**Static components:** README and operations docs.

**Moving components:** local services, model cache.

**Blockers:** Docker/Ollama availability.

**Strict gates:** setup must not require cloud credentials.

**Parallelization:** can run throughout as supporting work.

**Acceptance criteria:** fresh local setup is reproducible and documented.

## Strict Gates

### Bootstrap Gate

- Repo structure matches the specification.
- `make setup` passes.
- `make lint` passes.
- `make test` passes.
- `make eval` passes.
- `make watchlist` returns Standing Watchlist and Builder's Action List.
- `make coordination-check` passes.

### Core Value Loop Gate

- `make ingest FILE=...` stages a real digest.
- `make signals` emits ranked signals.
- `make signals-lifecycle` shows persisted lifecycle state.
- `make blueprint` emits Markdown and JSON artifacts.
- `make experiment ID=...` runs a validated DAG contract.
- Run metadata includes trace id, config hash, model id, commit SHA, dataset version.

### Security Gate

- MCP-2, MCP-5, MCP-7, MCP-11 tests pass.
- Direct tool calls are impossible from orchestrator nodes.
- Tool descriptions are sanitized.
- Tool outputs are scanned before context re-entry.
- Sandbox denies network by default.
- Unsafe commands are blocked.

### Retrieval Gate

- Tier 1 agentic search works before Tier 2 is enabled.
- Tier 2 only remains enabled if benchmarked recall/latency improves.
- Attribution blind spot test exists.
- Vector privacy audit exists.
- RAG poisoning suite exists.

### Evaluation Gate

- Signal precision and recall are measured.
- Grounded answer rate is measured.
- Retrieval hit@5 is measured.
- Unsafe tool block rate is measured.
- CoT faithfulness is measured.
- MCP compliance equals 1.00.
- Promptfoo scorecard is emitted.

### Wave Boundary Rule

No critical blocker can cross a wave boundary unresolved. A high blocker can cross only if logged in `docs/blockers.md` with owner, review date, and explicit workaround.

## Blockers And Deviations

The live blocker table is in `docs/blockers.md`. The live deviation log is in `docs/deviations.md`.

Any deviation from this plan or from `signalforge-aegis.md` must be logged before merge. Deviation approval is required when it affects architecture, security, storage, evaluation targets, or model/runtime strategy.

## Seven-Day Timeline

### Day 1: Foundation

- Repo, config, Make targets
- Coordination and handoff system
- Bootstrap validation
- Initial service scripts

Gate: `make setup`, `make lint`, `make test`, `make coordination-check`.

### Day 2: Runtime And Service Smoke Tests

- Ollama model availability check
- Python package import checks
- FastAPI health/status check
- Streamlit shell check
- Phoenix service check if Docker is running

Gate: local services can start or produce clear actionable failure.

### Day 3: Digest Parser And Chunker

- Markdown parser
- Metadata preservation
- Section-aware chunking
- Staged artifact writer

Gate: one digest stages deterministic chunks.

### Day 4: Retrieval And Corpus Query Baseline

- Tier 1 agentic search over staged files
- Retrieval trace object
- Basic uncertainty trigger
- Retrieval tests

Gate: a known query retrieves the expected staged source.

### Day 5: Signal Extraction And Lifecycle

- Signal extraction
- SQLite signal lifecycle store
- Status transition tests
- Signal map artifact

Gate: extracted signal is persisted and can transition through valid lifecycle states.

### Day 6: Blueprint Compiler

- Blueprint JSON and Markdown output
- Experiment card schema
- BlueprintMemory skeleton
- Artifact export

Gate: ranked signals produce blueprint artifacts and experiment card JSON.

### Day 7: One Experiment Graph And Eval Run

- One validator-gated DAG
- Broker policy check
- Promptfoo smoke eval
- Run report with trace metadata

Gate: one digest produces staged corpus, ranked signals, blueprint, experiment DAG, scorecard, and report.

## Thirty-Day Timeline

### Week 1: MVP Data Plane And Blueprint Compiler

- Finish ingestion
- Finish Tier 1 retrieval baseline
- Finish signal lifecycle v1
- Finish blueprint compiler v1

Gate: digest-to-blueprint loop works locally.

### Week 2: Harness And Broker

- Stateless broker core
- SQLite task handles
- MCP controls
- Tool registry provenance
- Sandbox runner
- Read-only filesystem/git/search tools

Gate: experiment DAG can use brokered read-only tools safely.

### Week 3: Evaluation And Observability

- Promptfoo golden suite
- Phoenix trace exporter
- DuckDB scorecards
- CoT faithfulness
- Attribution blind spot tests
- Vector privacy audit
- RAG poisoning tests

Gate: `make eval` emits real scorecard and fails on security regressions.

### Week 4: Productization And Frontier Experiments

- Streamlit dashboard views
- FastAPI job/status endpoints
- Watchlist deltas
- Builder's Action List
- Tier 2 hybrid retrieval benchmark
- Optional Qdrant adapter
- Optional cloud baseline comparison

Gate: full digest-to-experiment-to-feedback loop runs locally and updates lifecycle, confidence, watchlist, report, and scorecard.

## Multi-CLI And Subagent Work Division

### Wave 0: Single-Owner Setup

- Coordination system
- Plan document
- Recommendations backlog
- Deviation and blocker logs

### Wave 1: Parallel Foundations

- Config/storage agent
- Ingestion agent
- Broker policy agent
- Eval harness agent
- API/UI shell agent

Merge gate: shared types compile, migrations initialize, `make lint && make test`.

### Wave 2: Core Value Loop

- Signal lifecycle agent
- Retrieval Tier 1 agent
- Blueprint compiler agent
- Orchestrator DAG agent

Merge gate: `make ingest`, `make signals`, `make blueprint`, `make experiment`, traceable artifacts.

### Wave 3: Execution Spine

- Broker runtime agent
- Sandbox/tool adapter agent
- Task handle agent
- Security/red-team agent

Merge gate: broker red-team tests pass, sandbox denies network, task state survives restart.

### Wave 4: Measurement And Feedback

- Promptfoo/golden suite agent
- Phoenix/DuckDB agent
- BlueprintMemory feedback agent
- Watchlist/reporting agent

Merge gate: `make eval` scorecard plus signal/blueprint/watchlist feedback.

### Wave 5: Advanced Retrieval

- Hybrid index agent
- BGE-M3 adapter agent
- Attribution/privacy audit agent
- GraphRAG/Qdrant benchmark agent

Merge gate: Tier 2 stays enabled only if benchmark evidence justifies it.

## Handoff And Logging Protocol

The full protocol is in `docs/handoff-protocol.md`.

Summary:

1. Claim a task in `.coordination/tasks/`.
2. Record owner, files, expected tests, blockers.
3. Work only inside owned file scope.
4. Before stopping, write a handoff in `.coordination/handoffs/`.
5. Run `make coordination-check`.
6. Coordinator merges by wave and gate order.

Task states:

- `planned`
- `claimed`
- `in_progress`
- `blocked`
- `ready_for_review`
- `merged`
- `superseded`

## Test Plan

Required on every feature task:

- `make lint`
- targeted package tests
- affected integration tests
- golden test update when core behavior changes

Required at wave gates:

- `make setup`
- `make test`
- `make eval`
- `make coordination-check`

Required CLI smoke tests once implemented:

- `make ingest FILE=<sample>`
- `make signals`
- `make signals-lifecycle`
- `make blueprint`
- `make experiment ID=exp-001`
- `make watchlist`
- `make report`

## Recommendations Not In Active Plan

Recommendations that are useful but not currently active live in `docs/recommendations-backlog.md`. They are never deleted silently. They are either promoted into this plan, deferred with rationale, rejected with rationale, or left as new.

## Assumptions And Defaults

- `docs/implementation-plan.md` is the canonical implementation plan.
- `signalforge-aegis.md` is the canonical product/architecture spec.
- Default model path is `router -> qwen3.5:35b-a3b-coding-nvfp4 -> opt-in cloud`.
- ACT-2 is the default autonomy tier.
- Tier 1 agentic search ships before LanceDB/BGE-M3 hybrid indexing.
- SQLite + filesystem are authoritative for MVP state.
- DuckDB is analytical; LanceDB is episodic/retrieval.
- FastAPI and Streamlit are inspection surfaces, not the primary UX.
- Cloud APIs, Qdrant, GraphRAG, and direct MLX-LM usage remain optional until benchmark evidence justifies them.
- Multiple CLIs may run concurrently only through `.coordination` ownership and handoff protocol.
