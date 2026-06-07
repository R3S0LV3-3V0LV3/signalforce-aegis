# Recommendations Backlog

Recommendations live here when they are useful but not yet part of the active implementation plan. This file is append-only except for status updates and promotion links.

## Status Values

- `new`
- `accepted`
- `deferred`
- `rejected`
- `promoted-to-plan`

## Template

```markdown
### REC-0000: Title

- Status:
- Source:
- Date added:
- Related feature stream:
- Recommendation:
- Why not active yet:
- Promotion criteria:
- Risk if ignored:
- Decision history:
```

## Backlog

### REC-0001: Unsupervised Skill Discovery For Experiment Reuse

- Status: deferred
- Source: enhancement analysis
- Date added: 2026-06-07
- Related feature stream: FS-06
- Recommendation: explore unsupervised clustering of successful experiment patterns for reuse.
- Why not active yet: high effort and not required for the MVP loop.
- Promotion criteria: at least 20 successful experiment runs exist.
- Risk if ignored: repeated manual experiment design.
- Decision history: parked until experiment corpus exists.

### REC-0002: Qdrant Benchmark Adapter

- Status: deferred
- Source: `signalforge-aegis.md`
- Date added: 2026-06-07
- Related feature stream: FS-04
- Recommendation: add Qdrant as an optional retrieval backend for benchmarks.
- Why not active yet: embedded LanceDB/BM25 is the MVP default.
- Promotion criteria: Tier 1 or LanceDB Tier 2 fails benchmark recall/latency targets.
- Risk if ignored: fewer retrieval backend comparisons.
- Decision history: keep optional.

### REC-0003: GraphRAG Global Theme Extraction

- Status: deferred
- Source: `signalforge-aegis.md`
- Date added: 2026-06-07
- Related feature stream: FS-04
- Recommendation: add LazyGraphRAG or LightRAG for global corpus questions.
- Why not active yet: Tier 1 and signal lifecycle must work first.
- Promotion criteria: global theme queries become a repeated workflow.
- Risk if ignored: weaker corpus-wide synthesis.
- Decision history: implement adapter after Tier 1/Tier 2 gates.

### REC-0004: Optional Cloud Baseline Endpoints

- Status: deferred
- Source: `signalforge-aegis.md`
- Date added: 2026-06-07
- Related feature stream: FS-09
- Recommendation: add opt-in frontier API baselines for benchmark deltas.
- Why not active yet: local-first design must not depend on cloud credentials.
- Promotion criteria: local model quality needs calibrated comparison.
- Risk if ignored: less visibility into local-vs-frontier gap.
- Decision history: keep behind explicit config flag.

### REC-0005: MLX-LM Fine-Grained Experiments

- Status: deferred
- Source: `signalforge-aegis.md`
- Date added: 2026-06-07
- Related feature stream: FS-13
- Recommendation: add MLX-LM direct runners for model internals and LoRA experiments.
- Why not active yet: Ollama 0.19+ is the default serving path.
- Promotion criteria: experiment needs direct MLX API access.
- Risk if ignored: reduced low-level model experimentation.
- Decision history: optional only.

### REC-0006: MCP Apps Dashboard Integration

- Status: deferred
- Source: MCP July 28 RC section
- Date added: 2026-06-07
- Related feature stream: FS-11
- Recommendation: expose dashboard fragments as sandboxed MCP Apps.
- Why not active yet: local FastAPI/Streamlit inspection is enough for MVP.
- Promotion criteria: broker server-card/app integration becomes required.
- Risk if ignored: less protocol-native UI integration.
- Decision history: revisit after broker core exists.

### REC-0007: DPoP And Workload Identity Federation Adapters

- Status: deferred
- Source: MCP July 28 RC section
- Date added: 2026-06-07
- Related feature stream: FS-07
- Recommendation: plan auth adapters for DPoP and WIF.
- Why not active yet: local-first single-user broker does not need them at MVP.
- Promotion criteria: external MCP servers or multi-user use is introduced.
- Risk if ignored: later auth migration cost.
- Decision history: keep architecture-compatible.

### REC-0008: Richer Dashboard Beyond Streamlit

- Status: deferred
- Source: productization discussion
- Date added: 2026-06-07
- Related feature stream: FS-11
- Recommendation: replace or supplement Streamlit with a richer app later.
- Why not active yet: Streamlit is sufficient for inspection.
- Promotion criteria: repeated dashboard workflows exceed Streamlit ergonomics.
- Risk if ignored: lower UX polish.
- Decision history: not part of MVP.

### REC-0009: CI Workflow After Git Initialization

- Status: deferred
- Source: bootstrap audit
- Date added: 2026-06-07
- Related feature stream: FS-13
- Recommendation: add GitHub Actions or local CI once repo is initialized.
- Why not active yet: current directory has no `.git`.
- Promotion criteria: repo is initialized and remote exists.
- Risk if ignored: regressions depend on local discipline.
- Decision history: blocked by git setup.

### REC-0010: Model Cache Pruning Automation

- Status: deferred
- Source: hardware constraints
- Date added: 2026-06-07
- Related feature stream: FS-13
- Recommendation: add model/artifact cache budget checks and pruning.
- Why not active yet: model pulls are not verified yet.
- Promotion criteria: local model cache exceeds 80 GB or multiple heavy models are used.
- Risk if ignored: SSD pressure and swap instability.
- Decision history: add after model workflow stabilizes.

### REC-0011: Upgrade Node Before Promptfoo Pin Removal

- Status: promoted-to-plan
- Source: dependency compatibility calculation
- Date added: 2026-06-07
- Related feature stream: FS-09, FS-13
- Recommendation: upgrade Node from `20.19.5` to at least `20.20.0` or `22.22.0` before removing the `promptfoo@0.119.0` pin.
- Why not active yet: no longer applicable; promoted and completed through FS-13 runtime calibration.
- Promotion criteria: met on 2026-06-07 by activating Node `26.0.0` and upgrading Promptfoo to `0.121.15`.
- Risk if ignored: latest Promptfoo cannot be installed cleanly under the old Node engine constraint.
- Decision history: promoted on 2026-06-07; `~/.local/bin/node` now points to Homebrew Node `26.0.0`, `promptfoo` is upgraded to `0.121.15`, and the dependency matrix was recalibrated.
