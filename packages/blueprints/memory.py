from dataclasses import dataclass, field

from blueprints.compiler import Blueprint


@dataclass
class BlueprintMemory:
    revisions: list[Blueprint] = field(default_factory=list)

    def record(self, blueprint: Blueprint) -> None:
        self.revisions.append(blueprint)
