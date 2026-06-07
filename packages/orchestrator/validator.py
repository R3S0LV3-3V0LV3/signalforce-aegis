from orchestrator.dag import Dag


def validate_dag(dag: Dag) -> list[str]:
    node_ids = {node.id for node in dag.nodes}
    errors: list[str] = []
    for source, target in dag.edges:
        if source not in node_ids:
            errors.append(f"missing source node: {source}")
        if target not in node_ids:
            errors.append(f"missing target node: {target}")
    return errors
