from orchestrator.dag import Dag, DagNode


def experiment_card_dag(card_id: str) -> Dag:
    return Dag(
        nodes=(
            DagNode(id="plan", kind="planner", outputs=("plan",)),
            DagNode(id="verify", kind="verifier", inputs=("plan",), outputs=("evidence",)),
            DagNode(id="score", kind="judge", inputs=("evidence",), outputs=("score",)),
        ),
        edges=(("plan", "verify"), ("verify", "score")),
    )
