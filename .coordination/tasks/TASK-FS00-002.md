# TASK-FS00-002: Source-Backed Implementation Research Guide

- Status: merged
- Owner: codex
- Feature stream: FS-00
- Wave: Wave 0
- File scope: `docs/source-backed-implementation-guide.md`, `docs/implementation-plan.md`, `docs/README.md`, `scripts/coordination_status.py`, `.coordination/tasks/TASK-FS00-002.md`, `.coordination/handoffs/20260607-0154-TASK-FS00-002.md`
- Source guide sections: Research Provenance, Retrieval Policy Stack, Context Engineering And Memory Separation, Orchestration And Validator-Gated DAG Execution, Stateless MCP-Style Broker And Tool Security
- Dependency gate: Bootstrap documentation gate
- Start time: 2026-06-07
- Target completion: 2026-06-07
- Blockers: none
- Deviations: none

## Objective

Create a source-backed implementation guide for the specialized techniques named in `signalforge-aegis.md`, using BrightData research to identify public primary papers, specifications, and official documentation.

## In Scope

- BrightData-backed source discovery.
- Supplementary implementation guide.
- Linkage from the canonical implementation plan and docs index.
- Coordination validator updates so the guide is required.

## Out Of Scope

- Implementing the runtime feature streams.
- Benchmarking the cited techniques.
- Pulling local models or starting Docker services.

## Expected Commands

- `make lint`
- `make test`
- `make eval`
- `make coordination-check`

## Acceptance Criteria

- Specialized techniques have source-backed implementation guidance.
- The implementation plan points to the supplementary guide.
- Coordination validation fails if the guide is missing core sections.
- Work is logged with a handoff record.

## Source-Backed Wiring

- Interface proof: `docs/source-backed-implementation-guide.md` exists and is linked from the plan.
- Gate proof: `coordination-check` requires source guide anchors.
- Deferred/blocked dependencies: runtime technique implementation remains feature-stream gated.

## Handoff Notes

Handoff: `.coordination/handoffs/20260607-0154-TASK-FS00-002.md`
