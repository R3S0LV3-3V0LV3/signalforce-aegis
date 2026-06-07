from broker.policy import BrokerPolicy
from common.config import load_settings
from signal_lifecycle.status import SignalStatus, can_transition


def test_settings_have_safe_bootstrap_defaults() -> None:
    settings = load_settings()

    assert settings.broker.autonomy_tier == "ACT-2"
    assert settings.broker.deny_network_by_default is True


def test_broker_policy_safe_defaults_pass() -> None:
    BrokerPolicy().assert_safe_defaults()


def test_broker_policy_rejects_dynamic_command_construction() -> None:
    policy = BrokerPolicy(allow_dynamic_command_construction=True)

    try:
        policy.assert_safe_defaults()
    except ValueError as error:
        assert "MCP-2" in str(error)
    else:
        raise AssertionError("expected MCP-2 policy failure")


def test_signal_lifecycle_allows_expected_transition() -> None:
    assert can_transition(SignalStatus.FRESH, SignalStatus.VALIDATED)
    assert not can_transition(SignalStatus.ARCHIVED, SignalStatus.FRESH)
