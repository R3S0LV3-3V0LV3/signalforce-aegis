from dataclasses import dataclass


@dataclass(frozen=True)
class HybridIndexConfig:
    bm25_enabled: bool = True
    dense_enabled: bool = False
    rrf_k: int = 60
