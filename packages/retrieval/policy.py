from dataclasses import dataclass


@dataclass(frozen=True)
class RetrievalDecision:
    should_retrieve: bool
    reason: str


def should_retrieve(uncertainty: float, threshold: float = 0.55) -> RetrievalDecision:
    if uncertainty >= threshold:
        return RetrievalDecision(True, "uncertainty threshold exceeded")
    return RetrievalDecision(False, "working context sufficient")
