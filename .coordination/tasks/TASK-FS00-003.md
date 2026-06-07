# TASK-FS00-003: Backbone Coverage And Dependency Routing

- Status: merged
- Owner: codex
- Feature stream: FS-00
- Wave: Wave 0
- File scope: `docs/source-backed-implementation-guide.md`, `docs/implementation-plan.md`, `docs/recommendations-backlog.md`, `.coordination/templates/`, `scripts/coordination_status.py`, `.coordination/tasks/TASK-FS00-003.md`, `.coordination/handoffs/20260607-0154-TASK-FS00-003.md`
- Source guide sections: Backbone Coverage Contract, Implementation Wiring Rules, Feature Routing Matrix, Dependency And Compatibility Matrix
- Dependency gate: Bootstrap dependencies; no runtime package additions without feature-stream gate
- Start time: 2026-06-07
- Target completion: 2026-06-07
- Blockers: none
- Deviations: none

## Objective

Expand the source-backed guide and implementation plan so all major, minor, and supplementary techniques are routed as functional backbone requirements with dependency gates and compatibility calculations.

## In Scope

- Major/minor/supplementary coverage classification.
- Feature-stream routing matrix.
- Dependency and compatibility matrix.
- Plan routing rules.
- Coordination template and validator updates.
- Recommendation entry for Node/Promptfoo upgrade sequencing.

## Out Of Scope

- Installing optional feature-stream dependencies.
- Changing the local Node version.
- Implementing runtime feature streams.

## Expected Commands

- `make coordination-check`
- `make lint`
- `make test`
- `make eval`

## Acceptance Criteria

- The source-backed guide covers all feature streams and technique classes.
- The implementation plan routes feature tasks through source guide sections, dependency gates, and wiring proof.
- Future task/handoff templates require source-backed wiring fields.
- The validator fails if the guide loses backbone/dependency/routing sections.

## Source-Backed Wiring

- Interface proof: coordination templates require guide sections, dependency gate, interface proof, and gate proof.
- Gate proof: `scripts/coordination_status.py` requires backbone, routing, and dependency anchors.
- Deferred/blocked dependencies: Promptfoo latest remains blocked by local Node `20.19.5`; keep `promptfoo@0.119.0`.

## Handoff Notes

Handoff: `.coordination/handoffs/20260607-0154-TASK-FS00-003.md`
