from blueprints.compiler import compile_blueprint
from broker.policy import BrokerPolicy
from context.budget import ContextBudgetManager
from ingestion.parser import DigestDocument
from orchestrator.graphs import experiment_card_dag
from orchestrator.validator import validate_dag
from retrieval.policy import should_retrieve
from signals.extractor import extract_signals


def test_pipeline_contract_compiles_blueprint(tmp_path) -> None:
    source = tmp_path / "digest.md"
    source.write_text("# Frontier Update\n\nMCP safety changed.", encoding="utf-8")
    document = DigestDocument(
        source_path=source,
        title="Frontier Update",
        body=source.read_text(encoding="utf-8"),
        sections=("Frontier Update",),
    )

    blueprint = compile_blueprint(extract_signals(document))

    assert blueprint.experiment_cards[0].id == "exp-001"


def test_orchestrator_dag_is_valid() -> None:
    assert validate_dag(experiment_card_dag("exp-001")) == []


def test_retrieval_trigger_uses_uncertainty() -> None:
    assert should_retrieve(0.9).should_retrieve is True
    assert should_retrieve(0.1).should_retrieve is False


def test_context_budget_rejects_overage() -> None:
    manager = ContextBudgetManager(token_ceiling=10)

    try:
        manager.assert_within_budget(11)
    except ValueError as error:
        assert "context budget exceeded" in str(error)
    else:
        raise AssertionError("expected context budget error")


def test_broker_policy_defaults_remain_safe() -> None:
    BrokerPolicy().assert_safe_defaults()
