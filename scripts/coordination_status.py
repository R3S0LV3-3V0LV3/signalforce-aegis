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

    for path in task_files:
        text = path.read_text(encoding="utf-8")
        state_match = re.search(r"^- Status:\s*(\S+)", text, re.MULTILINE)
        if not state_match:
            fail(f"{path} missing Status field")
        state = state_match.group(1)
        if state not in TASK_STATES:
            fail(f"{path} has invalid Status: {state}")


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
