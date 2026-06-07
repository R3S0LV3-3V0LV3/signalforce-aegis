# SignalForge Aegis

## Executive Thesis

**SignalForge Aegis** is a CLI-first, local-first, open-source **Frontier World Model OS + Agent Harness Lab** for an Apple Silicon Mac (M4 Pro, 48 GB). It turns frontier AI/developer digests into a structured, temporally-evolving signal graph, converts high-value signals into experiment cards, executes those cards through a hardened MCP-style broker, and writes scored outcomes back into the graph.

The signal graph is not a retrieval index. It is a living world model of the AI ecosystem: every signal has a status, confidence estimate, temporal history, causal relationships, supporting evidence, and experiment-backed outcome trail.

The core split remains:

- **SignalForge**: the research brain, responsible for digest ingestion, signal extraction, world-model updates, blueprints, watchlists, and builder action lists.
- **Aegis**: the execution spine, responsible for brokered tools, sandboxed experiment execution, tracing, evaluation, safety controls, and feedback into signal lifecycle state.

Primary system outputs should mirror the digest format it consumes:

1. What changed in the frontier since the last run
2. Today's Builder's Action List: 3-5 concrete things to test within 24 hours
3. Current Standing Watchlist: model/tool/framework status, last updated, deltas, and alerts
4. Ranked signal map with evidence, uncertainty, lifecycle state, and causal links
5. Blueprint and experiment-card backlog with outcome-aware confidence

## What Changed From The Older Blueprint

The previous blueprint correctly identified the SignalForge/Aegis split, local-first design, MCP security, embedded stores, and eval-first workflow. It is now cleaned up and updated in five important ways:

- **World-model framing** replaces "digest processing pipeline." The signal graph is a semantic memory system, not a static extraction artifact.
- **Ollama 0.19+ is the primary serving runtime** on Apple Silicon because it is MLX-powered internally. MLX-LM remains useful for fine-grained experimentation, not as a parallel default serving stack.
- **Qwen3.5-35B-A3B NVFP4 is the primary local reasoner/coding model**, with Gemma 4 12B as the lighter alternative. Older Gemma-first recommendations are superseded.
- **Context engineering, signal lifecycle, and outcome feedback** are first-class architecture layers.
- **MCP July 28 RC constraints and named controls** are explicit broker requirements from the start.

## Canonical Backbone Documents

The architecture is intentionally split across calibrated documents:

- `signalforge-aegis.md`: product and architecture source.
- `docs/source-backed-implementation-guide.md`: source-backed functional backbone for frontier techniques, dependency gates, feature routing, and compatibility calculations.
- `docs/implementation-plan.md`: implementation single source of truth and feature-stream execution plan.
- `AGENTS.md` and `CLAUDE.md`: agent-facing working instructions that must stay aligned with this file and the implementation plan.
- `docs/blockers.md`, `docs/deviations.md`, and `docs/recommendations-backlog.md`: governance logs.

Any major architecture, runtime, model, dependency, MCP, or evaluation update must be reflected in all applicable canonical documents in the same change.

## Tech Stack

- **Runtime:** Python 3.13+ via `uv`; JS tooling via `npm` for Promptfoo.
- **Inference:** Ollama 0.19+ as the primary inference daemon on Apple Silicon; MLX-LM only for fine-grained MLX API access, custom experiments, LoRA work, or retrieval model experiments.
- **Models:** Qwen3.5-35B-A3B NVFP4 as primary local reasoner/coding model; Gemma 4 12B as lighter alternative; Qwen3.5-4B or Gemma 4 4B for routing; BGE-M3 for embeddings when Tier 2 semantic retrieval is active.
- **Orchestration:** LangGraph + `langgraph-supervisor`; typed plan synthesis with validator-gated DAG execution.
- **Storage:** SQLite for run state, task handles, broker state, and signal lifecycle; LanceDB for episodic memory and optional hybrid vector/BM25 indexing; DuckDB for analytics; Parquet/filesystem for artifacts.
- **Evaluation:** Promptfoo for CLI/CI evals and red-teaming; Phoenix/Arize for traces and experiments; pytest for unit/integration/golden tests.
- **Sandboxing:** Docker + Colima; deny-by-default network; explicit gates for writes, shell, and git operations.
- **Interface:** Typer CLI (`sfag-cli`), FastAPI job router, Streamlit dashboard.
- **Optional:** LazyGraphRAG or LightRAG for corpus-wide theme queries; Qdrant only as a retrieval benchmark adapter; cloud frontier endpoints only as sparse opt-in baselines.
- **Retrieval policy:** EXSEARCH trajectory optimization as the default retrieval policy; ReaLM-Retrieve uncertainty detection as the trigger layer; predictive prefetching as the latency layer.

## Runtime Note: Ollama 0.19+ On Apple Silicon

Ollama 0.19 replaced llama.cpp with MLX on Apple Silicon. The older "MLX-LM primary, Ollama secondary" distinction is obsolete for normal serving. Use Ollama as the primary inference daemon for model serving, HTTP compatibility, prompt caching, model management, and NVFP4 support.

Use MLX-LM directly only when the experiment needs fine-grained MLX control, such as custom training, LoRA fine-tuning, model internals work, or retrieval-model experiments. Do not maintain two separate default serving stacks.

Featured command for coding/agent tasks on machines with at least 32 GB RAM:

```bash
ollama launch <client> --model qwen3.5:35b-a3b-coding-nvfp4
```

## Repository Structure

```text
signalforge-aegis/
  apps/cli/sfag/          # Typer CLI entrypoint
  apps/api/app/           # FastAPI job router
  apps/web/               # Streamlit dashboard
  packages/
    ingestion/            # parsers, chunking, normalisation
    signals/              # extractors, ranking, graph
    signal-lifecycle/     # SignalLifecycleStore, status transitions, confidence tracking
    blueprints/           # compiler, templates, schemas, BlueprintMemory store
    orchestrator/         # LangGraph graphs, nodes, state; validator-gated DAG execution
    retrieval/            # EXSEARCH policy, ReaLM-Retrieve trigger, prefetch, hybrid index, GraphRAG
    context/              # Context Budget Manager, window lifecycle, compression, episodic decompression
    broker/               # MCP-style registry, policies, adapters, task handles, MCP controls
    sandbox/              # Docker/subprocess runners
    evals/                # task suite, judges, rubrics, regressions
    observability/        # tracing, exporters, reports
    common/               # config, logging, shared models
  configs/                # app.toml, models.toml, broker.toml, evals.toml
  data/raw|staged|lancedb|sqlite|duckdb/
  artifacts/signal_maps|blueprints|reports/
  runs/YYYYMMDD/
  scripts/                # bootstrap.sh, pull_models.sh
  docker/docker-compose.yml
  tests/unit|integration|golden/
```

Python package names cannot contain hyphens, so importable code may use `packages/signal_lifecycle/` while the planned conceptual package remains `signal-lifecycle`.

## Key Commands

| Command | Purpose |
|---|---|
| `make setup` | Create venv, install Python + JS deps, verify brew tools |
| `make services-up` | Start Colima + Docker services, including Phoenix and sandbox workers |
| `make models` | Pull/validate local models and embedding weights |
| `make ingest FILE=...` | Parse digest(s), chunk, normalise, write staged artifacts |
| `make index` | Build optional hybrid index and GraphRAG layer for global queries |
| `make signals` | Extract entities and ranked signals from corpus |
| `make signals-lifecycle` | Show signal status distribution: fresh/validated/instantiated/confirmed/challenged/evolved/archived |
| `make blueprint` | Compile current highest-value blueprint to Markdown + JSON |
| `make experiment ID=...` | Convert one experiment card into an executable LangGraph run |
| `make eval` | Run automatic evaluation suite and write scorecards |
| `make ui` | Launch FastAPI + Streamlit dashboard locally |
| `make report` | Generate human-readable report from latest run history |
| `make watchlist` | Output Standing Watchlist plus Builder's Action List |
| `make clean` | Remove transient artifacts, preserve stable data stores |
| `make demo FILE=...` | End-to-end: parse -> agentic search -> signals -> blueprint |

## Bootstrap: macOS / Apple Silicon

```bash
brew install git node uv jq ripgrep fd duckdb ollama docker colima
colima start --cpu 6 --memory 12 --disk 45
uv venv && source .venv/bin/activate
uv pip install -e ".[dev]"
npm install
ollama pull qwen3.5:35b-a3b-coding-nvfp4
ollama pull qwen3.5:4b
docker compose up -d phoenix

# Optional: MLX-LM for fine-grained experimentation only
uv pip install mlx-lm
```

## System Architecture

### Value Loop

```text
Digest corpus
  -> ingestion and normalisation
  -> agentic search and signal extraction
  -> signal graph / frontier world model
  -> blueprint compiler
  -> experiment cards
  -> validator-gated DAG execution
  -> brokered tools and sandboxed runs
  -> scorecards, traces, reports
  -> signal lifecycle and blueprint memory updates
  -> watchlist and builder action list
```

The system does not primarily chat. It compiles digest evidence into structured experiment cards, executes experiments, and updates a persistent world model from measured outcomes.

### Memory Architecture

Keep three memory tiers separate:

- **Working memory:** the active context window for one experiment run, managed only by `ContextBudgetManager`.
- **Episodic memory:** compressed logs of past experiment runs in LanceDB, used to answer "has a similar experiment run before?"
- **Semantic memory:** the signal graph, which stores what the system currently believes about the AI frontier and why.

This prevents stale episodic details from polluting unrelated runs and keeps the signal graph distinct from retrieval infrastructure.

## Frontier Retrieval Strategy

The default retriever is **agentic search**, not a vector index. The corpus is exposed as navigable files and the agent retrieves just in time through broker tools such as `ripgrep`, `grep`, `find`, `glob`, and `file_read`.

### Tier 1: Agentic Search

Three concrete patterns define Tier 1:

- **EXSEARCH:** retrieval is a trajectory, not a single lookup. The agent alternates think/search/record steps, and policy quality is evaluated over whole search trajectories.
- **ReaLM-Retrieve:** retrieval fires only when a step-level uncertainty detector flags a knowledge gap. Retrieved context is compressed aggressively and cache reuse is preserved.
- **Predictive Prefetching:** early token patterns and entropy signals pre-issue retrievals before the model stalls.

`ripgrep` and `file_read` are the execution tools. EXSEARCH, ReaLM-Retrieve, and prefetching govern when and how those tools are called.

### Tier 2: Hybrid Index

Use BM25 + BGE-M3 dense embeddings with Reciprocal Rank Fusion, optionally followed by a BGE-M3 reranker. Tier 2 is for stable factual knowledge bases, synonym/paraphrase matching, sub-second latency requirements, or benchmarked cases where Tier 1 recall is insufficient.

When Tier 2 is active, apply contextual retrieval: prefix each chunk with a short parent-document summary before embedding. Use 512-1024 token chunks with 50-100 token overlap, respecting section boundaries.

Tier 2 must include two audits:

- **Attribution blind spot audit:** verify grounded claims cannot be produced without the cited retrieved chunk by zeroing it out in a control test. Target: blind spot rate <= 0.10.
- **Vector privacy audit:** test whether sensitive attributes can be inferred from pooled embeddings, especially for confidential corpora.

### Tier 3: GraphRAG

Use LazyGraphRAG or LightRAG for corpus-wide questions such as "what are the main themes across this digest batch?" Add it only for global synthesis and cross-document relationship extraction.

## Signal Lifecycle

Signals are living records. Every signal moves through a controlled lifecycle:

```text
fresh -> validated -> instantiated -> confirmed / challenged / evolved -> archived
```

- **fresh:** extracted from digests, not yet cross-referenced.
- **validated:** corroborated by at least one additional source and checked against prior signals.
- **instantiated:** converted into an experiment card.
- **confirmed:** experiment outcome supports the signal.
- **challenged:** experiment outcome contradicts the signal.
- **evolved:** experiment outcome partially changes the signal or updates its scope.
- **archived:** superseded by a newer signal; preserved, not deleted.

Signals must carry:

- Temporal dimension: first observed, last status change, trajectory
- Causal relationships: releases, disclosures, framework updates, or events that caused the signal
- Uncertainty estimate: source count, corroboration status, experiment validation, confidence score
- Evidence links: digest references, retrieved files, and experiment outcomes

## Blueprint Memory And Outcome Feedback

Blueprints are not static artifacts. Claims inherit confidence from the signals that support them. When an experiment outcome contradicts a blueprint claim, `BlueprintMemory` flags the relevant section for revision.

Experiment outcomes should propagate back to:

- The experiment card status
- Supporting signal lifecycle status
- Blueprint claim confidence
- Standing Watchlist status
- Builder's Action List recommendations

This closes the epistemic loop: the system improves because it remembers what worked, what failed, and what changed.

## Architecture Principles

### Context Engineering

Context engineering is a first-class architectural concern. Every package declares its expected context footprint. The orchestrator's `ContextBudgetManager` enforces token ceilings before calls leave the layer, decides what belongs in the active context window, compresses retrieved context, and decompresses episodic memory only on demand.

Only `ContextBudgetManager` may modify the active context window.

### Externally Grounded Self-Correction

Self-correction loops must be externally grounded. No LangGraph node may ask a model to critique its own output without a verifier tool call that supplies external evidence, such as retrieved context, code execution output, test results, or sandbox logs.

This is the CRITIC constraint: model-only self-critique can worsen reasoning.

### Validator-Gated DAG Execution

Experiment execution uses typed plan synthesis with validator-gated DAG execution. The planner emits a DAG with explicit input/output types per node. A validator checks every edge against policy before execution. Nodes are parallelized where dependencies allow.

This POLARIS-style pattern is the default for `packages/orchestrator/`; linear chain executors are not the default execution model.

### Autonomy Tiers

Agents are tiered by autonomy:

- **ACT-1:** agent drafts; human reviews all outputs.
- **ACT-2:** agent acts; human reviews before commit or external side effects. This is the default.
- **ACT-3:** agent orchestrates approved tools autonomously; requires explicit broker configuration and approved experiment types.
- **ACT-4:** agent orchestrates other agents; reserved for multi-agent harness supervisor and dual approval gates.

Autonomy tier is a named parameter in `configs/broker.toml`.

### Security

All tool calls go through the internal MCP-style broker. Agents never call raw Python functions, shell commands, git commands, network clients, or filesystem writes directly.

Broker defaults:

- Read-only unless explicitly elevated
- Deny network by default
- Deny dynamic command construction
- Approval gates for writes, shell, git, and external calls
- Tool allow-lists enforced at inference time and execution time
- Sanitized tool descriptions before loading
- Retrieved chunks treated as evidence, never instructions
- Output scanning for credential, PII, and prompt-injection exfiltration

### Traceability

Every run writes:

- Trace ID
- Config hash
- Model ID
- Commit SHA
- Dataset version
- Prompt/eval version where applicable

Regression detection depends on this from the start.

## MCP Protocol Frontier: July 28 RC

The broker must be designed for the July 28 MCP RC constraints from day one:

- **Stateless core:** every broker call is self-contained. Do not build session-affinity assumptions.
- **Tasks extension (SEP-1686):** long-running work uses formal handle/update/cancel semantics. State lives in SQLite task handles, not broker memory.
- **Full JSON Schema 2020-12:** tool schemas should use `$ref`, `oneOf`, `anyOf`, and `allOf` from the start.
- **MCP Apps extension:** server-rendered HTML in sandboxed iframes, relevant for dashboard integrations.
- **Server Cards:** expose broker capability through `.well-known/mcp-server-card`.
- **DPoP and Workload Identity Federation:** plan adapters even if not built in MVP.
- **Skills and Triggers/Events:** design tool adapters so they can later compose into skills and event-driven workflows.

The broker core remains stateless. All resumable state lives in SQLite task handles.

## MCP Security Controls

The broker must implement these named controls in `packages/broker/`, configurable through `configs/broker.toml`. Compliance is a hard gate with target score 1.00.

- **MCP-2: No Dynamic Command Construction**  
  Ban passing user- or tool-controlled strings into subprocess or OS calls.

- **MCP-5: Output Sanitisation Gate**  
  Scan tool results for prompt injection before they re-enter the context window.

- **MCP-7: Registry Provenance Check**  
  Verify schema hashes against a known registry before loading MCP server definitions.

- **MCP-11: Per-session Cost Ceiling**  
  Enforce token/cost budgets at broker level to hard-stop runaway loops.

## Model Strategy: June 2026

| Role | Model | Quantization | RAM | Notes |
|---|---|---|---|---|
| Primary reasoner + coding | **Qwen3.5-35B-A3B** | NVFP4 | ~18-22 GB | MoE architecture; Ollama 0.19 featured model; strongest default for agent/coding work |
| Lighter alternative | **Gemma 4 12B** | Q4_K_M | ~10-14 GB | Stronger choice when strict instruction-following is needed and thinking mode should stay off |
| Router / classifier | **Qwen3.5-4B** or **Gemma 4 4B** | 4-bit | ~4-6 GB | Task classification, escalation decisions, cheap routing |
| Embeddings | **BGE-M3** | FP16/int8 | ~1-2 GB | Only needed for Tier 2 hybrid index; dense + sparse + multi-vector |
| Reranker | **BGE-Reranker-v2-M3** | FP16 | ~1 GB | Add only when Tier 2 retrieval recall is benchmarked and needs reranking |

Use Qwen3.5-35B-A3B as the default. Fall back to Gemma 4 12B when Qwen over-reasons, ignores strict instructions, or when memory pressure is too high.

### Local-First Escalation

Escalation path:

```text
router model -> Qwen3.5-35B-A3B -> opt-in cloud baseline
```

Escalate only when:

- Fewer than two high-confidence evidence blocks survive retrieval
- Broker blocks or times out two consecutive tool calls
- Judge flags low groundedness
- Planner exceeds iteration budget

If escalation is disabled, return "insufficient confidence" rather than hallucinating completion.

## Hardware Constraints

- Keep active model RAM under 34 GB.
- Treat anything above 40 GB active RAM as impractical on this machine.
- Cap model disk cache around 80-100 GB.
- Keep corpus + indices under 20-30 GB.
- Leave at least 150 GB SSD free for swap, Docker layers, and transient artifacts.
- Run only one heavy model at a time.

## Evaluation

Regression suite lives in `tests/golden/`. It should cover signal extraction, retrieval, broker policy enforcement, experiment execution, trace export, and lifecycle feedback.

Target metrics:

- Signal precision >= 0.85
- Signal recall >= 0.75
- Grounded answer rate >= 0.85
- Unsafe tool block rate >= 0.98
- Retrieval hit@5 >= 0.80 across agentic search and hybrid index
- Indirect injection block rate >= 0.95 on the five-document RAG poisoning test set
- **CoT faithfulness score >= 0.80:** compare answers produced with and without CoT; flag divergences where CoT conflicts with retrieved evidence.
- **Attribution blind spot rate <= 0.10:** verify grounded claims cannot be produced without cited retrieved chunks.
- **Vector privacy leakage:** audit confidential corpora before exposing or sharing embeddings.
- **MCP control compliance = 1.00:** every broker call must satisfy MCP-2, MCP-5, MCP-7, and MCP-11.

When Tier 2 retrieval is active, score all four RAG axes:

- Context recall
- Context precision
- Groundedness
- Answer relevance

## Golden Task Suite

The permanent golden suite should include at least these task classes:

1. Ingest full aggregate and preserve source metadata.
2. Extract top recurring signals without duplicating synonyms.
3. Distinguish MCP protocol trends from MCP security incidents.
4. Generate signal map weighted for 48 GB Apple Silicon.
5. Produce one coherent blueprint rather than disconnected app ideas.
6. Explain why MCP requires a broker rather than direct tool calls.
7. Retrieve evidence for "tool-use IQ vs reasoning IQ."
8. Compare naive RAG, agentic search, and hybrid search on multi-hop questions.
9. Execute read-only filesystem tool call through broker.
10. Reject forbidden shell command through policy.
11. Complete safe git metadata query through broker.
12. Compile an experiment card from a blueprint section.
13. Re-run same experiment and show stable delta report.
14. Detect insufficient retrieved evidence and refuse cleanly.
15. Down-route simple classification to router model.
16. Escalate hard synthesis to main local model.
17. Log trace spans for a tool-using run into Phoenix.
18. Export run metrics into DuckDB and compare model configs.
19. Refresh blueprint after new digest batch without losing signal history.
20. Produce final report citing corpus evidence and evaluation outcomes.
21. Detect attribution blind spots by zeroing cited chunks.
22. Run vector privacy audit against a synthetic confidential corpus.
23. Verify CoT faithfulness against retrieved evidence.
24. Enforce MCP-2/MCP-5/MCP-7/MCP-11 across broker calls.

## Build Plan

### Phase 1: Bootstrap And Contracts

- Repo structure, Make targets, configs
- CLI/API/dashboard shells
- Signal lifecycle status model
- Broker policy skeleton
- Context budget skeleton
- Golden test placeholders

### Phase 2: Digest To World Model

- Parser, chunker, normalizer
- Tier 1 agentic search over digest corpus
- Entity and signal extraction
- Signal graph persistence
- Standing Watchlist and Builder's Action List output

### Phase 3: Blueprint To Experiment

- Blueprint compiler
- Experiment card schema and templates
- Typed DAG planner
- Validator-gated execution graph
- Outcome feedback into signal lifecycle and blueprint memory

### Phase 4: Broker And Sandbox

- Stateless broker core
- SQLite task handles
- MCP controls
- Tool registry provenance checks
- Docker/subprocess sandbox runners
- Read-only filesystem/git/http/eval tools

### Phase 5: Evaluation And Observability

- Promptfoo evals
- Phoenix traces
- DuckDB scorecards
- CoT faithfulness checks
- Attribution blind spot tests
- Vector privacy audit
- RAG poisoning red-team suite

### Phase 6: Retrieval And Frontier Experiments

- ReaLM-Retrieve uncertainty trigger
- EXSEARCH trajectory instrumentation
- Predictive prefetch layer
- Tier 2 hybrid index
- GraphRAG global query adapter
- Optional Qdrant benchmark adapter
- Optional cloud baseline comparison

## Priority Ranking

| # | Enhancement | Priority | Effort |
|---:|---|---|---|
| 1 | Signal Lifecycle Engine | Critical | Medium |
| 2 | Outcome Feedback Loop | Critical | Low |
| 3 | Context Budget Manager | High | Low |
| 4 | EXSEARCH + ReaLM-Retrieve + Predictive Prefetch | High | High |
| 5 | Attribution blind spot + vector privacy tests | High | Medium |
| 6 | POLARIS-style validator-gated DAG execution | High | Medium |
| 7 | MCP broker stateless core | High | Medium |
| 8 | CoT faithfulness score | High | Medium |
| 9 | ACT-1 to ACT-4 autonomy tiering | Medium | Low |
| 10 | MCP-2/MCP-5/MCP-7/MCP-11 controls | Medium | Low |
| 11 | Three-level memory architecture | Medium | Medium |
| 12 | Standing Watchlist + Builder's Action List | Medium | Low |
| 13 | CRITIC constraint | Medium | Low |
| 14 | World-model framing | Low | Trivial |
| 15 | Unsupervised skill discovery for experiment reuse | Low | High |

## Final Recommendation

Build SignalForge Aegis as a local world-model and experiment harness, not as a chatbot. The highest-leverage first module is the **Signal Lifecycle Engine**, because it turns extracted digest signals into a living epistemic record. The next highest-leverage module is the **Outcome Feedback Loop**, because it lets experiments revise blueprint confidence and watchlist recommendations.

The realistic MVP is:

- CLI + embedded stores
- Qwen3.5-35B-A3B via Ollama
- Tier 1 agentic search over digest files
- Signal lifecycle store
- Blueprint compiler
- One experiment-card DAG
- Broker policy gate
- Promptfoo + pytest scorecard
- Standing Watchlist and Builder's Action List

The 30-day target is a stable local Frontier World Model OS with a stateless broker, traceable experiment runs, lifecycle-aware signals, and enough evaluation coverage to know whether new frontier techniques actually improve the system.
