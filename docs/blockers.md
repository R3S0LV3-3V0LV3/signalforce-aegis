# Blockers Log

This file tracks implementation blockers. No critical blocker may cross a wave boundary unresolved.

## Severity Values

- `low`
- `medium`
- `high`
- `critical`

## Status Values

- `open`
- `watching`
- `blocked`
- `resolved`

## Template

```markdown
### BLK-0000: Title

- Status:
- Severity:
- Feature stream:
- Owner:
- Description:
- Why blocked:
- Unblocking condition:
- Next action:
- Review date:
- Linked tasks:
```

## Active Blockers

### BLK-0001: Repository Has No Git Metadata

- Status: watching
- Severity: medium
- Feature stream: FS-01, FS-10, FS-13
- Owner: coordinator
- Description: run metadata currently reports `commit_sha = no-git`.
- Why blocked: this workspace has no `.git` directory.
- Unblocking condition: initialize git or clone from an initialized repository.
- Next action: decide when repository versioning should start.
- Review date: 2026-06-14
- Linked tasks: TASK-FS01-001, TASK-FS13-001

### BLK-0002: Heavy Model Pulls Not Verified

- Status: watching
- Severity: medium
- Feature stream: FS-13
- Owner: runtime agent
- Description: configured Ollama models are declared but not verified as present.
- Why blocked: pulling Qwen3.5-35B-A3B is heavyweight and should be explicit.
- Unblocking condition: run `make models` or add a non-pulling model availability check.
- Next action: implement model validation that does not force large downloads.
- Review date: 2026-06-14
- Linked tasks: TASK-FS13-002

### BLK-0003: Live Docker Services Not Verified

- Status: watching
- Severity: low
- Feature stream: FS-08, FS-10, FS-13
- Owner: operations agent
- Description: Phoenix and sandbox-worker are configured but not verified live in this audit.
- Why blocked: service startup is environment-dependent.
- Unblocking condition: run `make services-up` and health checks.
- Next action: add non-destructive service health check target.
- Review date: 2026-06-14
- Linked tasks: TASK-FS13-003
