# TASK-FS13-001: Runtime Mainline Upgrade And Document Calibration

- Status: merged
- Owner: codex
- Feature stream: FS-13
- Wave: Wave 0
- File scope: `AGENTS.md`, `CLAUDE.md`, `signalforge-aegis.md`, `docs/source-backed-implementation-guide.md`, `docs/implementation-plan.md`, `docs/recommendations-backlog.md`, `package.json`, `package-lock.json`, `uv.lock`, `.coordination/tasks/TASK-FS13-001.md`, `.coordination/handoffs/20260607-0207-TASK-FS13-001.md`
- Source guide sections: Dependency And Compatibility Matrix, Feature Routing Matrix, Runtime And Model Serving, Evaluation And Observability
- Dependency gate: FS-13 runtime/ops and FS-09 Promptfoo eval smoke
- Start time: 2026-06-07
- Target completion: 2026-06-07
- Blockers: none
- Deviations: none

## Objective

Recalibrate required documents against the same frontier backbone and activate current compatible runtime/tooling mainlines for Node, uv, Promptfoo, and supporting Homebrew tools.

## In Scope

- Verify and activate Homebrew Node/uv mainlines.
- Upgrade Promptfoo to the latest compatible release under active Node.
- Refresh Python lock with uv.
- Align `AGENTS.md`, `CLAUDE.md`, `signalforge-aegis.md`, implementation plan, source guide, and recommendations backlog.
- Record compatibility calculations and validation results.

## Out Of Scope

- Pulling local models.
- Starting Docker/Colima services.
- Installing optional gated dependencies such as LangGraph, LanceDB/BGE-M3, Phoenix/OpenTelemetry, Qdrant, or MLX-LM.

## Expected Commands

- `make setup`
- `make coordination-check`
- `make lint`
- `make test`
- `make eval`

## Acceptance Criteria

- `node --version` resolves to the active compatible mainline.
- `uv --version` resolves to the active Homebrew mainline.
- Promptfoo latest compatible release runs under the active Node.
- Canonical docs reference the same backbone documents and dependency matrix.
- Full bootstrap gates pass.

## Source-Backed Wiring

- Interface proof: `package.json` and lockfiles carry the active Promptfoo/Node-compatible eval dependency; docs carry the calibrated dependency matrix.
- Gate proof: `make eval` runs under Promptfoo `0.121.15`; `make coordination-check` passes with required docs.
- Deferred/blocked dependencies: optional feature-stream dependencies remain gated until their streams reach implementation.

## Handoff Notes

Handoff: `.coordination/handoffs/20260607-0207-TASK-FS13-001.md`
