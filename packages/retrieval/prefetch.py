from dataclasses import dataclass


@dataclass(frozen=True)
class PrefetchHint:
    query: str
    priority: int = 0
