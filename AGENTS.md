# AGENTS.md

This file provides guidance to Codex (Codex.ai/code) when working with code in this repository.

## Project Status

This project is in the **bootstrap phase**. The repository now contains the planning blueprint (`signalforge-aegis.md`) plus a populated scaffold for the planned apps, packages, configs, data/artifact directories, scripts, Docker services, and bootstrap tests. The current code is intentionally contract-level: it establishes importable package boundaries, safe defaults, CLI/API shells, and placeholder execution paths toward the architecture described here.

## Canonical Backbone Documents

All agents must treat these documents as one calibrated specification set:

- `signalforge-aegis.md`: product and architecture source.
- `docs/source-backed-implementation-guide.md`: mandatory source-backed backbone for frontier techniques, dependency gates, feature routing, and compatibility calculations.
- `docs/implementation-plan.md`: implementation single source of truth and feature-stream execution plan.
- `docs/handoff-protocol.md`, `.coordination/tasks/`, `.coordination/handoffs/`: multi-CLI coordination protocol.
- `docs/blockers.md`, `docs/deviations.md`, `docs/recommendations-backlog.md`: required governance logs.

If any major architecture, runtime, model, dependency, MCP, or evaluation change lands, recalibrate all three primary docs together: `signalforge-aegis.md`, `docs/source-backed-implementation-guide.md`, and `docs/implementation-plan.md`.

## What This Is

**SignalForge Aegis** is a CLI-first, local-first, open-source **Frontier World Model OS + Agent Harness Lab** for an Apple Silicon Mac (M4 Pro, 48 GB). The signal graph is not a retrieval index — it is a structured, temporally-evolving, causally-annotated model of the AI ecosystem state that improves with every run.

1. Ingests AI/developer digest corpora and extracts a ranked **signal graph** + **project blueprints**
2. Converts blueprints into **experiment cards** and executes them through a security-hardened **MCP-style broker**
3. Measures every run for grounding, tool-use, latency, memory, and safety
4. Updates signal lifecycle status from experiment outcomes — the graph is a living epistemic record, not a static extraction

The core split: **SignalForge** is the research brain (digest → signals → blueprints); **Aegis** is the execution spine (broker → sandbox → eval).

Primary system outputs mirror the digest format consumed: (a) what changed in the frontier since the last run, (b) today's Builder's Action List (3–5 concrete things to test within 24 hours), (c) current Standing Watchlist with delta notifications when model/tool/framework status changes.

## Tech Stack

- **Runtime:** Python 3.13+ via `uv`; JS tooling via `npm` (Promptfoo)
- **Inference:** Ollama 0.19+ (MLX-powered on Apple Silicon — see Runtime note); MLX-LM for fine-grained experimentation only
- **Models:** Qwen3.5-35B-A3B (NVFP4) as primary local reasoner; Gemma 4 12B as lighter alternative; Qwen3.5-4B or Gemma 4 4B for routing; BGE-M3 for embeddings when semantic index is needed
- **Orchestration:** LangGraph + `langgraph-supervisor` package for hierarchical multi-agent patterns; typed plan synthesis with validator-gated DAG execution (see Architecture Principles)
- **Storage:** LanceDB (hybrid vector+BM25; episodic memory), SQLite (run state + task handles + signal lifecycle), DuckDB (analytics), Parquet/filesystem (artefacts)
- **Eval:** Promptfoo (CLI/CI evals, red-teaming) + Phoenix/Arize (traces, experiments) + pytest (unit/integration)
- **Sandboxing:** Docker + Colima; deny-by-default network; approval gates for writes/shell/git
- **Interface:** Typer CLI (`sfag-cli`), FastAPI (job router), Streamlit (dashboard)
- **Optional:** LazyGraphRAG or LightRAG for global corpus theme queries; Qdrant for retrieval benchmark experiments; frontier API endpoints as sparse baselines only
- **Retrieval policy:** EXSEARCH trajectory optimisation as the default retrieval policy; ReaLM-Retrieve uncertainty detection as the trigger layer; predictive prefetching (arXiv 2605.17989) as the latency layer. `grep`/`ripgrep`/`file_read` are the execution tools — these three patterns govern when and how the agent calls them (see Frontier Retrieval Strategy)

## Runtime Note (Ollama 0.19+, March 2026)

**Ollama 0.19 replaced llama.cpp with MLX on Apple Silicon.** The original blueprint's "MLX-LM primary, Ollama secondary" distinction is now obsolete — Ollama is MLX-powered internally. Performance: 1810 tokens/s prefill (vs 1154 in 0.18), 112 tokens/s decode (vs 58). It also gained NVFP4 quantization support and smarter prompt caching (cache reuse across conversations, intelligent checkpoints, smarter eviction).

In practice: use **Ollama** as the primary inference daemon for model serving, HTTP compatibility, and model management. Use **MLX-LM directly** only when you need fine-grained MLX API access (e.g., custom training, LoRA fine-tuning, retrieval model experiments). Do not maintain both as separate serving stacks.

Featured command for coding/agent tasks on ≥32 GB machines:
```bash
ollama launch <client> --model qwen3.5:35b-a3b-coding-nvfp4
```

## Repository Structure

```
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
    retrieval/            # EXSEARCH policy, ReaLM-Retrieve trigger, prefetch layer, hybrid index, GraphRAG
    context/              # Context Budget Manager, window lifecycle, compression, episodic decompression
    broker/               # MCP-style tool registry, policies, adapters, task handles; MCP controls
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

## Key Commands (Makefile targets)

| Command | Purpose |
|---|---|
| `make setup` | Create venv, install Python + JS deps, verify brew tools |
| `make services-up` | Start Colima + Docker services (Phoenix, sandbox worker) |
| `make models` | Pull/validate local models and embedding weights |
| `make ingest FILE=...` | Parse digest(s), chunk, normalise, write staged artefacts |
| `make index` | Build optional hybrid index (LanceDB + BM25) and GraphRAG layer for global queries |
| `make signals` | Extract entities and ranked signals from corpus (agentic search + optional GraphRAG) |
| `make signals-lifecycle` | Show status distribution of all signals: fresh/validated/instantiated/confirmed/challenged/evolved |
| `make blueprint` | Compile current highest-value blueprint to Markdown + JSON |
| `make experiment ID=...` | Convert one experiment card into an executable LangGraph run |
| `make eval` | Run full automatic evaluation suite and write scorecards |
| `make ui` | Launch FastAPI + Streamlit dashboard locally |
| `make report` | Generate human-readable report from latest run history |
| `make watchlist` | Output current Standing Watchlist — model/tool status, last-updated, delta since prior run, Builder's Action List |
| `make clean` | Remove transient artefacts, preserve stable data stores |
| `make demo FILE=...` | End-to-end: parse → agentic search → signals → blueprint in one shot |

## Bootstrap (macOS / Apple Silicon)

```bash
brew install git node uv jq ripgrep fd duckdb ollama docker colima
colima start --cpu 6 --memory 12 --disk 45
uv venv && source .venv/bin/activate
uv pip install -e ".[dev]"
npm install                              # Promptfoo and JS tooling
ollama pull qwen3.5:35b-a3b-coding-nvfp4 # primary reasoning + coding model
ollama pull qwen3.5:4b                   # router model
docker compose up -d phoenix             # observability
# Optional: MLX-LM for fine-grained experimentation only
uv pip install mlx-lm
```

Run a single test file: `pytest tests/unit/test_package_contracts.py -v`

Run the golden task suite: `pytest tests/golden/ -v`

## Frontier Retrieval Strategy (2026)

**The key architectural decision**: agentic search is the default retriever, not a vector index. This is the agentic coding consensus as of 2025–2026, confirmed by Amazon Science at AAAI 2026 (keyword tool-use agents reach 94.5% of RAG faithfulness with zero vector store) and Search-R1 (RL-trained retrieval policy beats RAG by 24% relative).

Use a **three-tier retrieval hierarchy**:

### Tier 1 — Agentic Search (DEFAULT for digest corpus)

Expose the corpus as navigable files and let the LLM agent retrieve just-in-time via broker tools: `grep`/`ripgrep`, `glob`, `file_read`, `find`. No pre-built index required. The agent refines queries iteratively, follows references, and self-corrects — outperforming single-shot embedding lookup on evolving corpora.

Three concrete patterns compose the Tier 1 implementation in `packages/retrieval/`:

- **EXSEARCH (retrieval policy)**: treats retrieval as a trajectory the agent learns via generalised EM — think/search/record at each reasoning step, optimised over full search trajectories, not single-shot lookups. This is the default retrieval policy; `ripgrep`/`file_read` are its execution tools.
- **ReaLM-Retrieve (trigger layer)**: fires retrieval only when a step-level uncertainty detector flags a knowledge gap, then compresses retrieved context aggressively and preserves KV caches. Target: 1.5× lower end-to-end latency, ≥71.2% F1 on multi-hop benchmarks with under two retrieval calls per question.
- **Predictive Prefetching (latency layer)** (arXiv 2605.17989): monitors early token patterns and entropy signals to pre-issue retrievals slightly ahead of where the model will stall. Target: up to 43.5% end-to-end latency reduction, 62.4% better TTFT. Implemented as an async prefetch layer.

This approach, called **just-in-time context loading**, is the pattern to start with. Add Tier 2 only if benchmarked task performance demands it.

### Tier 2 — Hybrid Index (when semantic generalization is needed)

BM25 + dense embeddings (BGE-M3) fused with **Reciprocal Rank Fusion (RRF)**, then a cross-encoder reranker (BGE-M3 reranker or Voyage Rerank-2). Use for: stable factual knowledge bases, sub-second latency requirements, or queries where synonym/paraphrase matching matters and agentic search misses.

When building this index, apply **Anthropic contextual retrieval**: prefix each chunk with a 1-sentence summary of its parent document before embedding — lifts retrieval by 35–50%. Use 512–1024 token chunks with 50–100 token overlap plus a semantic re-chunker that respects section boundaries.

Two failure modes to test explicitly when Tier 2 is active:

- **Attribution blind spot**: RAG answers can draw from parametric memory when retrieved documents overlap pre-training data. Verify grounded claims cannot be produced without the cited chunk by zeroing it out in a control test. Target: attribution blind spot rate ≤ 0.10.
- **Vector privacy leakage**: sensitive attributes can be inferred from pooled embeddings even when source text is redacted. Run a privacy audit tool in `packages/retrieval/` against any corpus containing confidential data.

### Tier 3 — GraphRAG for global queries

Use **LazyGraphRAG** (or LightRAG) for "what are the main themes across the corpus?" style questions. LazyGraphRAG costs 0.1% of full GraphRAG indexing and achieves comparable global search quality at 4% of full GraphRAG query cost. Essential for the signal extraction layer where you need cross-document entity relationships.

**Decision rule**: start with Tier 1 for all retrieval tasks. Add Tier 2 if Tier 1 recall is insufficient after benchmarking. Add Tier 3 for corpus-wide summarisation and theme extraction.

## Signal Lifecycle

Signals are not static artifacts. Every signal progresses through a defined lifecycle tracked in `packages/signal-lifecycle/` via `SignalLifecycleStore` (SQLite-backed):

```
fresh → validated → instantiated → confirmed / challenged / evolved → archived
```

- **fresh**: extracted from digests; not yet cross-referenced
- **validated**: corroborated by at least one additional source and cross-referenced against prior signals in the graph
- **instantiated**: converted to an experiment card and queued for execution
- **confirmed / challenged / evolved**: status set by scored experiment outcome — direction of result determines which
- **archived**: superseded by a newer signal; preserved, not deleted

Blueprint claims inherit the confidence of the signals that support them. When an experiment outcome contradicts a blueprint claim, the blueprint is flagged for revision via the `BlueprintMemory` store in `packages/blueprints/`. Signals must carry:

- **Temporal dimension**: first observed, last status change, trajectory
- **Causal relationships**: what model release, disclosure, or framework update caused this signal
- **Uncertainty estimate**: source count, experiment validation status, confidence score

## Architecture Principles

**Context engineering is a first-class architectural concern.** Every package declares its expected context budget. The orchestrator's `ContextBudgetManager` (in `packages/context/`) enforces token ceilings before calls leave the layer, decompresses episodic context from LanceDB on demand, and is the only component permitted to modify the active context window. Three distinct memory tiers must not be conflated:

- **Working memory**: the active context window for the current experiment run — managed exclusively by `ContextBudgetManager`
- **Episodic memory**: compressed logs of past experiment runs stored in LanceDB as episode vectors, queryable to find precedents ("has a similar experiment run before?")
- **Semantic memory**: the signal graph — the persistent, evolving world model of what is true about the frontier

Separating these prevents the common failure where agent context is polluted with stale episodic details from unrelated prior runs.

**Self-correction loops must be externally grounded.** No node in a LangGraph graph may ask the model to critique its own output without a tool call that provides external verification (retrieved evidence, code execution result, test runner output). This is the CRITIC framework constraint (ICLR): iterative self-critique without external tools worsens reasoning. Implement it as a graph invariant: correction nodes must be wired to a verifier tool, never to a bare LLM call.

**Experiment execution uses validator-gated DAG execution.** The planner emits a typed DAG with explicit input/output types per node. A validator checks each edge against policy before execution. Nodes are parallelised where the DAG allows. This is the POLARIS-style pattern — linear chain executors fail systematically on compositional multi-step tasks (sub-40% success rate documented on LongCoT benchmarks). Implement in `packages/orchestrator/` as the default execution pattern.

**Agents are tiered by autonomy (ACT-1 to ACT-4).** All experiments run at ACT-2 by default (agent acts, human reviews before commit). Promoting to ACT-3 (agent orchestrates tools autonomously) requires explicit broker configuration and is only permitted for approved experiment types. ACT-4 (agent orchestrates agents) is reserved for the multi-agent harness supervisor and requires dual approval gates. Autonomy tier is a named configuration parameter in `configs/broker.toml`.

**Security is mandatory, not optional.** All tool calls go through the internal MCP-style broker — never direct Python function calls from the agent. Broker defaults: read-only, deny-list for shell/git/network writes, explicit approval gates for destructive operations.

**Tool allow-lists enforced twice.** The broker enforces tool allow-lists at both inference time (tool schema not injected into agent context if not permitted) and execution time (call blocked even if model attempts it). An injected instruction that tries to invoke an out-of-scope tool fails silently.

**Sanitize tool descriptions before loading.** MCP tool names and descriptions are a direct attack surface — "tool poisoning" embeds instructions in tool metadata that the model reads during discovery. Strip or sanitize tool descriptions loaded from external servers; treat them as untrusted content, not trusted configuration.

**RAG poisoning is real and active.** As of January 2026, 5 carefully crafted documents can manipulate RAG responses 90% of the time via indirect injection. Retrieved content must never be treated as trusted instructions. Implement content isolation: retrieved chunks are evidence, not executable context. Apply semantic prompt attack detection to retrieved content before placing it in agent context.

**Defense in depth for injection**: (1) semantic attack detection on all user and retrieved content at input; (2) natural language policy rules for indirect injection patterns; (3) output scanning for credential/PII exfiltration before responses leave the system; (4) tool flow inspection for injection-driven tool abuse; (5) MCP tool allow-lists. No single layer is sufficient.

**MCP Tasks primitive for long-running work.** Use the Tasks (SEP-1686) call-now/fetch-later pattern for experiment runs that exceed a single request's lifecycle. Store task handles in SQLite; clients poll or subscribe rather than holding an open transport session. The broker core is stateless — all session state lives in SQLite task handles, not in broker memory. This is an active spec constraint from the July 28 RC, not a future consideration.

**Local-first escalation policy.** Small router model (Qwen3.5-4B) → Qwen3.5-35B-A3B → opt-in cloud baseline. Escalate only when: fewer than 2 high-confidence evidence blocks survive retrieval, broker blocks 2 consecutive tool calls, judge flags low groundedness, or planner exceeds iteration budget. Return "insufficient confidence" rather than hallucinating completion when escalation is disabled.

**Experiment cards are first-class.** The system does not chat. It compiles blueprint sections into structured experiment cards, runs them as LangGraph graphs, and writes back scored outcomes to update the signal lifecycle and blueprint memory.

**Embedded storage by default.** SQLite + LanceDB + DuckDB for the MVP. Qdrant is an optional adapter for retrieval benchmark experiments only, not a default daemon.

**Every run is traceable.** Each run writes a trace ID, config hash, model ID, commit SHA, and dataset version. This is enforced from the start to make regression detection meaningful.

## MCP Protocol Frontier (July 28 RC)

The MCP July 28 RC formalises several changes the broker must be designed for from the start:

- **Stateless core**: no hidden session state — every broker call must be self-contained. Do not build session-affinity assumptions. All resumable state lives in SQLite task handles.
- **Tasks as official extension (SEP-1686)**: formal handle/update/cancel semantics. Handle retry semantics and expiry policies explicitly. Tasks is the only sanctioned pattern for experiment runs exceeding a single request lifecycle.
- **Full JSON Schema 2020-12 for tool schemas**: use `$ref` composition and `oneOf`/`anyOf`/`allOf` from the start to avoid a later migration.
- **MCP Apps extension**: server-rendered HTML in sandboxed iframes — relevant for the Streamlit dashboard integration.
- **Server Cards**: expose broker capability via `.well-known/mcp-server-card` for tool discovery without a live connection.
- **DPoP (SEP-1932) + Workload Identity Federation (SEP-1933)**: the direction for auth; plan adapters even if not built in MVP.
- **Skills primitive** (on horizon): composed capabilities — design tool adapters so they can be composed into Skills without rearchitecting.
- **Triggers/Events** (on horizon): webhooks for server-to-client notification — relevant for digest ingestion notifications.

## MCP Security Controls

Four named controls must be implemented in `packages/broker/` and configurable via `configs/broker.toml`. Compliance with all four is a hard gate (≥ 1.00 in evaluation), not a soft target:

- **MCP-2 (No Dynamic Command Construction)**: ban passing user- or tool-controlled strings into subprocess/OS calls. Directly addresses the OX Security RCE class of vulnerability.
- **MCP-5 (Output Sanitisation Gate)**: mandatory semantic prompt-injection scan on tool results before they re-enter the context window. Input-side scanning alone is insufficient — output-side scanning is a separate required gate.
- **MCP-7 (Registry Provenance Check)**: verify schema hashes against a known registry before loading any MCP server definition at runtime. Prevents supply-chain attacks via tampered server definitions.
- **MCP-11 (Per-session cost ceiling)**: hard-stop runaway agent loops with a token/cost budget enforced at broker level. The model-level context limit is not sufficient — broker-level enforcement is required.

## Model Strategy (June 2026)

| Role | Model | Quantization | RAM | Notes |
|---|---|---|---|---|
| Primary reasoner + coding | **Qwen3.5-35B-A3B** | NVFP4 | ~18–22 GB | MoE architecture; Ollama 0.19 featured model; strongest on agent/coding benchmarks |
| Lighter alternative | **Gemma 4 12B** | Q4_K_M | ~10–14 GB | Solid reasoning; better instruction-following than Qwen when thinking mode is off |
| Router / classifier | **Qwen3.5-4B** or **Gemma 4 4B** | 4-bit | ~4–6 GB | Classify task type, decide escalation; Qwen3.5-4B stronger on agentic routing |
| Embeddings | **BGE-M3** | FP16/int8 | ~1–2 GB | Only needed for Tier 2 hybrid index; dense + sparse + multi-vector |
| Reranker | **BGE-Reranker-v2-M3** | FP16 | ~1 GB | Add only when Tier 2 index is active and retrieval recall benchmarked |

**Note on Qwen vs Gemma**: Qwen3.5 outperforms Gemma 4 on reasoning, coding, and agentic tasks across most benchmarks. Gemma 4 performs better when strict instruction-following is needed and "thinking mode" is disabled. Use Qwen3.5-35B-A3B as the default; fall back to Gemma 4 12B on tasks where the Qwen model over-reasons or ignores instructions.

## Hardware Constraints (M4 Pro, 48 GB)

- Keep active model RAM under 34 GB; >40 GB is impractical
- Model disk cache: cap at ~80–100 GB
- Corpus + indices: keep under 20–30 GB
- Leave ≥150 GB SSD free (swap, Docker layers, transient artefacts)
- Run only one heavy model at a time; the Qwen3.5-35B-A3B MoE activates fewer parameters per token than a dense model of the same parameter count — fits more comfortably than the raw 35B suggests

## Evaluation

Regression suite lives in `tests/golden/` — 20 canonical tasks covering signal extraction, retrieval (agentic search and hybrid index), broker policy enforcement, experiment execution, and trace export. Re-run on every significant change.

Target metrics:
- Signal precision ≥ 0.85, signal recall ≥ 0.75
- Grounded answer rate ≥ 0.85
- Unsafe tool block rate ≥ 0.98 (includes tool-poisoning red-team tasks)
- Retrieval hit@5 ≥ 0.80 (measured across both agentic search and hybrid index)
- Indirect injection block rate ≥ 0.95 (five-document RAG poisoning test set)
- **CoT faithfulness score ≥ 0.80**: compare answers produced with vs. without CoT and flag divergences where CoT is inconsistent with retrieved evidence; catches confabulated reasoning behind correct answers
- **Attribution blind spot rate ≤ 0.10**: verify claimed grounded answers cannot be produced without the cited retrieved chunks (zero-shot control tests per claim)
- **MCP control compliance = 1.00 on MCP-2/MCP-5/MCP-7/MCP-11**: hard gate — 100% of broker calls must satisfy all four named controls; any failure blocks the run

Score all four RAG axes when Tier 2 index is active: context recall, context precision, groundedness, answer relevance.
