from dataclasses import dataclass
from datetime import UTC, datetime
from hashlib import sha256
from importlib.metadata import PackageNotFoundError, version
from pathlib import Path
from subprocess import run


@dataclass(frozen=True)
class RunMetadata:
    trace_id: str
    config_hash: str
    model_id: str
    commit_sha: str
    dataset_version: str
    created_at: datetime


def compute_config_hash(config_dir: Path = Path("configs")) -> str:
    digest = sha256()
    for path in sorted(config_dir.glob("*.toml")):
        digest.update(path.name.encode())
        digest.update(path.read_bytes())
    return digest.hexdigest()[:16]


def current_commit_sha() -> str:
    result = run(
        ["git", "rev-parse", "--short", "HEAD"],
        capture_output=True,
        check=False,
        text=True,
    )
    return result.stdout.strip() or "no-git"


def package_version() -> str:
    try:
        return version("signalforge-aegis")
    except PackageNotFoundError:
        return "0.0.0-local"


def new_run_metadata(model_id: str, dataset_version: str = "bootstrap") -> RunMetadata:
    created_at = datetime.now(UTC)
    trace_basis = f"{created_at.isoformat()}:{model_id}:{dataset_version}"
    return RunMetadata(
        trace_id=sha256(trace_basis.encode()).hexdigest()[:16],
        config_hash=compute_config_hash(),
        model_id=model_id,
        commit_sha=current_commit_sha(),
        dataset_version=dataset_version,
        created_at=created_at,
    )
