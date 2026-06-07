# TASK-FS00-004: FS-00 Closeout Validation

- Status: merged
- Owner: codex
- Feature stream: FS-00
- Wave: Wave 0
- File scope: `.coordination/`, `scripts/coordination_status.py`, `docs/blockers.md`, `.gitignore`
- Source guide sections: Backbone Coverage Contract, Implementation Wiring Rules, Feature Routing Matrix
- Dependency gate: Bootstrap coordination gate
- Start time: 2026-06-07
- Target completion: 2026-06-07
- Blockers: none
- Deviations: none

## Objective

Complete FS-00 by resolving stale coordination blockers, tracking handoff records, and enforcing handoff-instance validation in `coordination-check`.

## In Scope

- Resolve BLK-0001 now that git is initialized and pushed.
- Track handoff records as part of the coordination contract.
- Normalize legacy task and handoff records to the current source-backed fields.
- Validate merged task-to-handoff links.
- Validate handoff sections, task id consistency, and status values.

## Out Of Scope

- Product feature implementation.
- Docker/model verification.
- FS-01 storage work.

## Expected Commands

- `make coordination-check`
- `make lint`
- `make test`
- `make eval`

## Acceptance Criteria

- `make coordination-check` fails on missing or malformed handoff instances.
- Every merged task references an existing handoff file.
- BLK-0001 is moved to resolved blockers.
- FS-00 remains marked `merged`.
- Full bootstrap gates pass.

## Source-Backed Wiring

- Interface proof: task and handoff records now include source guide sections, dependency gates, and wiring proof fields.
- Gate proof: `coordination-check` validates task fields, handoff fields, task-handoff links, and status values.
- Deferred/blocked dependencies: Docker/model verification remains FS-13.

## Handoff Notes

Handoff: `.coordination/handoffs/20260607-0220-TASK-FS00-004.md`
