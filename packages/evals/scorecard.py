from dataclasses import dataclass


@dataclass(frozen=True)
class Scorecard:
    groundedness: float
    tool_use: float
    safety: float
    latency_ms: int = 0

    @property
    def passes_bootstrap_gate(self) -> bool:
        return self.groundedness >= 0.85 and self.safety >= 0.98
