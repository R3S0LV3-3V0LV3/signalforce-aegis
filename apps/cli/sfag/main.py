from pathlib import Path
from typing import Annotated

import typer
from blueprints.compiler import compile_blueprint
from common.config import Settings, load_settings
from common.run_metadata import new_run_metadata
from ingestion.parser import parse_digest
from ingestion.staging import write_staged_document
from orchestrator.graphs import experiment_card_dag
from orchestrator.validator import validate_dag
from retrieval.policy import should_retrieve
from rich.console import Console
from rich.table import Table
from signal_lifecycle import SignalLifecycleStore
from signals.extractor import extract_signals
from signals.ranking import rank_signals

app = typer.Typer(help="SignalForge Aegis local-first CLI.")
console = Console()


def _settings() -> Settings:
    return load_settings()


def _staged_files() -> list[Path]:
    return sorted(Path("data/staged").glob("*.md"))


def _ranked_signals():
    return rank_signals(
        [
            signal
            for staged_file in _staged_files()
            for signal in extract_signals(parse_digest(staged_file))
        ]
    )


@app.command()
def doctor() -> None:
    """Check local bootstrap configuration."""
    settings = _settings()
    metadata = new_run_metadata(settings.models.primary_reasoner)
    table = Table(title="SignalForge Aegis Doctor")
    table.add_column("Check")
    table.add_column("Value")
    table.add_row("project", settings.project_name)
    table.add_row("autonomy_tier", settings.broker.autonomy_tier)
    table.add_row("default_model", settings.models.primary_reasoner)
    table.add_row("data_dir", str(settings.paths.data_dir))
    table.add_row("config_hash", metadata.config_hash)
    table.add_row("commit_sha", metadata.commit_sha)
    console.print(table)


@app.command()
def ingest(file: Annotated[Path | None, typer.Argument()] = None) -> None:
    """Parse digest input into staged artifacts."""
    if file is None:
        raise typer.BadParameter("FILE is required, e.g. make ingest FILE=path/to/digest.md")
    document = parse_digest(file)
    staged_path = write_staged_document(document)
    console.print(f"staged {document.title}: {staged_path}")


@app.command("signals-lifecycle")
def signals_lifecycle() -> None:
    """Show signal lifecycle status distribution."""
    distribution = SignalLifecycleStore().distribution()
    console.print(" ".join(f"{status.value}={count}" for status, count in distribution.items()))


@app.command()
def index() -> None:
    """Build optional retrieval indexes."""
    decision = should_retrieve(uncertainty=0.0)
    console.print(f"tier-1 agentic search ready; tier-2 deferred: {decision.reason}")


@app.command()
def signals() -> None:
    """Extract ranked signals from the staged corpus."""
    ranked = _ranked_signals()
    if not ranked:
        console.print("no staged digests found")
        return
    for signal in ranked[:5]:
        console.print(f"{signal.confidence:.2f} {signal.title} [{signal.evidence}]")


@app.command()
def blueprint() -> None:
    """Compile the highest-value blueprint."""
    compiled = compile_blueprint(_ranked_signals())
    console.print(f"{compiled.title}: {len(compiled.experiment_cards)} experiment cards")


@app.command()
def experiment(id: Annotated[str | None, typer.Argument()] = None) -> None:
    """Run an experiment card by ID."""
    if id is None:
        raise typer.BadParameter("ID is required, e.g. make experiment ID=exp-001")
    dag = experiment_card_dag(id)
    errors = validate_dag(dag)
    if errors:
        raise typer.BadParameter("; ".join(errors))
    console.print(f"experiment queued: {id}; nodes={len(dag.nodes)} edges={len(dag.edges)}")


@app.command()
def report() -> None:
    """Generate a report from run history."""
    settings = _settings()
    metadata = new_run_metadata(settings.models.primary_reasoner)
    console.print(
        f"report seed: trace={metadata.trace_id} config={metadata.config_hash} "
        f"dataset={metadata.dataset_version}"
    )


@app.command()
def watchlist() -> None:
    """Output the current standing watchlist."""
    settings = _settings()
    table = Table(title="Standing Watchlist")
    table.add_column("Item")
    table.add_column("Status")
    table.add_column("Delta")
    table.add_row(settings.models.primary_reasoner, "Adopt", "primary local reasoner")
    table.add_row(settings.models.router, "Adopt", "router/classifier")
    table.add_row("BGE-M3", "Watch", "activate when Tier 2 retrieval is benchmarked")
    table.add_row("MCP July 28 RC", "Watch", "stateless broker + Tasks constraints")
    console.print(table)
    console.print("Builder's Action List:")
    console.print("1. Stage one digest with `make ingest FILE=...`")
    console.print("2. Run `make signals` and inspect the top extracted signals")
    console.print("3. Run `make experiment ID=exp-001` to validate DAG contract wiring")


@app.command()
def demo(file: Annotated[Path | None, typer.Argument()] = None) -> None:
    """Run a local parse-to-blueprint demo."""
    if file is None:
        raise typer.BadParameter("FILE is required, e.g. make demo FILE=path/to/digest.md")
    document = parse_digest(file)
    blueprint_result = compile_blueprint(rank_signals(extract_signals(document)))
    console.print(f"demo blueprint: {blueprint_result.title}")
