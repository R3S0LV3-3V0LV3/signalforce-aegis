from dataclasses import dataclass


@dataclass(frozen=True)
class ExperimentCard:
    id: str
    title: str
    objective: str
    success_metric: str
    autonomy_tier: str = "ACT-2"
