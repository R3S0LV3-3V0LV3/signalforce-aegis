from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

REQUIRED_DOCS = [
    "docs/implementation-plan.md",
    "docs/source-backed-implementation-guide.md",
    "docs/recommendations-backlog.md",
    "docs/deviations.md",
    "docs/blockers.md",
    "docs/handoff-protocol.md",
]

REQUIRED_DIRS = [
    ".coordination/tasks",
    ".coordination/handoffs",
    ".coordination/templates",
]

PLAN_REQUIRED_ANCHORS = [
    "Feature Streams",
    "Source-Backed Implementation Guidance",
    "Strict Gates",
    "Seven-Day Timeline",
    "Thirty-Day Timeline",
    "Multi-CLI And Subagent Work Division",
    "Handoff And Logging Protocol",
    "Recommendations Not In Active Plan",
]

GUIDE_REQUIRED_ANCHORS = [
    "Research Provenance",
    "Backbone Coverage Contract",
    "Implementation Wiring Rules",
    "Feature Routing Matrix",
    "Dependency And Compatibility Matrix",
    "Retrieval Policy Stack",
    "Context Engineering And Memory Separation",
    "Orchestration And Validator-Gated DAG Execution",
    "Stateless MCP-Style Broker And Tool Security",
    "Source-to-Feature Mapping",
]

FEATURE_IDS = {f"FS-{index:02d}" for index in range(14)}
TASK_STATES = {
    "planned",
    "claimed",
    "in_progress",
    "blocked",
    "ready_for_review",
    "merged",
    "superseded",
}

TASK_REQUIRED_FIELDS = [
    "Status:",
    "Owner:",
    "Feature stream:",
    "File scope:",
    "Source guide sections:",
    "Dependency gate:",
    "Blockers:",
    "Deviations:",
]

HANDOFF_REQUIRED_SECTIONS = [
    "## Summary",
    "## Files Changed",
    "## Commands Run",
    "## Tests",
    "## Source-Backed Wiring",
    "## Artifacts Created",
    "## Blockers",
    "## Deviations",
    "## Recommendations",
    "## Suggested Next Owner",
]


def fail(message: str) -> None:
    print(f"coordination-check failed: {message}", file=sys.stderr)
    raise SystemExit(1)


def read_text(path: str) -> str:
    target = ROOT / path
    if not target.exists():
        fail(f"missing required file: {path}")
    return target.read_text(encoding="utf-8")


def check_required_paths() -> None:
    for path in REQUIRED_DOCS:
        if not (ROOT / path).is_file():
            fail(f"missing required doc: {path}")
    for path in REQUIRED_DIRS:
        if not (ROOT / path).is_dir():
            fail(f"missing required directory: {path}")
    if not (ROOT / ".coordination/status.json").is_file():
        fail("missing .coordination/status.json")


def check_status_json() -> None:
    with (ROOT / ".coordination/status.json").open(encoding="utf-8") as handle:
        status = json.load(handle)

    states = set(status.get("task_states", []))
    if states != TASK_STATES:
        fail("status.json task_states do not match the required state set")

    features = status.get("features", {})
    if set(features) != FEATURE_IDS:
        missing = sorted(FEATURE_IDS - set(features))
        extra = sorted(set(features) - FEATURE_IDS)
        fail(f"status.json feature ids mismatch; missing={missing} extra={extra}")

    for feature_id, feature in features.items():
        state = feature.get("status")
        if state not in TASK_STATES:
            fail(f"{feature_id} has invalid status: {state}")
        if not feature.get("owner"):
            fail(f"{feature_id} is missing owner")


def check_implementation_plan() -> None:
    text = read_text("docs/implementation-plan.md")
    for anchor in PLAN_REQUIRED_ANCHORS:
        if anchor not in text:
            fail(f"implementation plan missing anchor: {anchor}")
    for feature_id in sorted(FEATURE_IDS):
        if feature_id not in text:
            fail(f"implementation plan missing feature stream: {feature_id}")
    for phrase in ["Day 1", "Day 7", "Week 1", "Week 4"]:
        if phrase not in text:
            fail(f"implementation plan missing timeline marker: {phrase}")


def check_source_backed_guide() -> None:
    text = read_text("docs/source-backed-implementation-guide.md")
    for anchor in GUIDE_REQUIRED_ANCHORS:
        if anchor not in text:
            fail(f"source-backed guide missing anchor: {anchor}")
    for source_hint in ["EXSEARCH", "ReaLM-Retrieve", "Predictive Prefetching", "MCP", "LangGraph"]:
        if source_hint not in text:
            fail(f"source-backed guide missing source hint: {source_hint}")


def check_templates() -> None:
    task_template = read_text(".coordination/templates/task-template.md")
    handoff_template = read_text(".coordination/templates/handoff-template.md")
    for field in [
        "Status:",
        "Owner:",
        "Feature stream:",
        "File scope:",
        "Source guide sections:",
        "Dependency gate:",
        "Acceptance Criteria",
        "Source-Backed Wiring",
    ]:
        if field not in task_template:
            fail(f"task template missing field: {field}")
    for field in [
        "Task id:",
        "Files Changed",
        "Commands Run",
        "Source-Backed Wiring",
        "Blockers",
        "Deviations",
    ]:
        if field not in handoff_template:
            fail(f"handoff template missing field: {field}")


def check_task_files() -> None:
    task_dir = ROOT / ".coordination/tasks"
    task_files = [path for path in task_dir.glob("TASK-*.md") if path.is_file()]
    if not task_files:
        fail("no task files found in .coordination/tasks")

    handoff_paths: set[Path] = set()

    for path in task_files:
        text = path.read_text(encoding="utf-8")
        for field in TASK_REQUIRED_FIELDS:
            if field not in text:
                fail(f"{path} missing required task field: {field}")

        task_id = path.stem
        if f"# {task_id}:" not in text:
            fail(f"{path} heading does not match task id")

        state_match = re.search(r"^- Status:\s*(\S+)", text, re.MULTILINE)
        if not state_match:
            fail(f"{path} missing Status field")
        state = state_match.group(1)
        if state not in TASK_STATES:
            fail(f"{path} has invalid Status: {state}")

        if state == "merged":
            handoff_match = re.search(
                r"\.coordination/handoffs/[\w.-]+\.md", text, re.MULTILINE
            )
            if not handoff_match:
                fail(f"{path} is merged but does not reference a handoff file")
            handoff_path = ROOT / handoff_match.group(0)
            if not handoff_path.is_file():
                fail(f"{path} references missing handoff file: {handoff_match.group(0)}")
            handoff_paths.add(handoff_path)

    check_handoff_files(handoff_paths)


def check_handoff_files(expected_paths: set[Path]) -> None:
    handoff_dir = ROOT / ".coordination/handoffs"
    handoff_files = [path for path in handoff_dir.glob("*.md") if path.name != "README.md"]
    if not handoff_files:
        fail("no handoff files found in .coordination/handoffs")

    for path in handoff_files:
        text = path.read_text(encoding="utf-8")
        for section in HANDOFF_REQUIRED_SECTIONS:
            if section not in text:
                fail(f"{path} missing required handoff section: {section}")

        heading_match = re.search(r"^# HANDOFF:\s*(TASK-[\w-]+)", text, re.MULTILINE)
        field_match = re.search(r"^- Task id:\s*(TASK-[\w-]+)", text, re.MULTILINE)
        status_match = re.search(r"^- Status:\s*(\S+)", text, re.MULTILINE)
        if not heading_match:
            fail(f"{path} missing HANDOFF heading task id")
        if not field_match:
            fail(f"{path} missing Task id field")
        if heading_match.group(1) != field_match.group(1):
            fail(f"{path} heading task id does not match Task id field")
        if not status_match:
            fail(f"{path} missing Status field")
        if status_match.group(1) not in TASK_STATES:
            fail(f"{path} has invalid Status: {status_match.group(1)}")

        task_path = ROOT / ".coordination/tasks" / f"{field_match.group(1)}.md"
        if not task_path.is_file():
            fail(f"{path} references missing task file: {task_path}")

    missing_expected = sorted(path for path in expected_paths if path not in handoff_files)
    if missing_expected:
        fail(f"merged tasks reference handoffs that were not validated: {missing_expected}")


def main() -> None:
    check_required_paths()
    check_status_json()
    check_implementation_plan()
    check_source_backed_guide()
    check_templates()
    check_task_files()
    print("coordination-check passed")


if __name__ == "__main__":
    main()
