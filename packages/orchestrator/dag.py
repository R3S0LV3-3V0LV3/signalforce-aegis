from dataclasses import dataclass, field


@dataclass(frozen=True)
class DagNode:
    id: str
    kind: str
    inputs: tuple[str, ...] = ()
    outputs: tuple[str, ...] = ()


@dataclass(frozen=True)
class Dag:
    nodes: tuple[DagNode, ...] = field(default_factory=tuple)
    edges: tuple[tuple[str, str], ...] = field(default_factory=tuple)
