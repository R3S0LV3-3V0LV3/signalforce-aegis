from dataclasses import dataclass


@dataclass(frozen=True)
class TraceContext:
    trace_id: str
    config_hash: str
    model_id: str
    commit_sha: str
    dataset_version: str
