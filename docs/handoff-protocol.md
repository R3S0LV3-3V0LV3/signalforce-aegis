# Multi-CLI Handoff Protocol

This protocol governs how multiple CLIs or subagents work on SignalForge Aegis without losing state or editing across each other's boundaries.

## Core Rules

1. Claim exactly one task before changing files.
2. Work only inside the task's declared file scope.
3. Do not edit shared files unless the task explicitly owns them.
4. Log blockers and deviations before handing off.
5. Write a handoff before stopping.
6. Run `make coordination-check` before handing off.

## Task Claim Process

1. Pick a task from `.coordination/tasks/` with status `planned`.
2. Change status to `claimed` or `in_progress`.
3. Set owner, start time, target files, expected commands, and expected gates.
4. If the task touches shared files, confirm it is marked as coordinator-owned or explicitly delegated.

## File Ownership Rules

Shared files:

- `Makefile`
- `pyproject.toml`
- `package.json`
- `uv.lock`
- `package-lock.json`
- `configs/*.toml`
- shared models and schemas
- migration files
- `docs/implementation-plan.md`
- `.coordination/status.json`

Only the coordinator edits shared files during parallel waves unless ownership is explicitly delegated in the task.

## Handoff Requirements

Write handoffs to `.coordination/handoffs/<YYYYMMDD-HHMM>-<task-id>.md`.

Required fields:

- Task id
- CLI/subagent id
- Start time
- End time
- Files changed
- Commands run
- Tests run
- Passing/failing status
- Artifacts created
- Blockers
- Deviations
- Follow-up recommendations
- Suggested next owner

## Blocker Process

If blocked:

1. Mark task status `blocked`.
2. Add or update entry in `docs/blockers.md`.
3. Record the unblocking condition.
4. Include blocker id in handoff.

## Deviation Process

If implementation needs to diverge from `signalforge-aegis.md` or `docs/implementation-plan.md`:

1. Stop implementation if deviation affects architecture, security, storage, or eval gates.
2. Add entry to `docs/deviations.md`.
3. Mark approval status.
4. Link the deviation to the task and handoff.

## Recommendation Process

If a useful idea is out of active scope:

1. Add it to `docs/recommendations-backlog.md`.
2. Include promotion criteria.
3. Reference it in the handoff.

## Merge Gate Process

At each wave boundary, coordinator verifies:

- No critical blockers are open.
- Required gates pass.
- All completed tasks have handoffs.
- Shared files have one final owner.
- Deviations are approved or remediated.

## Conflict Handling

If two agents need the same files:

1. Coordinator pauses both tasks.
2. Coordinator creates a narrow interface task.
3. Agents resume only after interface contract is merged.

## Required Commands Before Handoff

Minimum:

```bash
make coordination-check
```

For code changes:

```bash
make lint
make test
```

For eval or benchmark changes:

```bash
make eval
```
