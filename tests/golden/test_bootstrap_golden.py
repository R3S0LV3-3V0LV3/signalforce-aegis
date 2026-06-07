from signal_lifecycle.status import SignalStatus, can_transition


def test_signal_lifecycle_bootstrap_golden_path() -> None:
    assert can_transition(SignalStatus.FRESH, SignalStatus.VALIDATED)
    assert can_transition(SignalStatus.VALIDATED, SignalStatus.INSTANTIATED)
    assert can_transition(SignalStatus.INSTANTIATED, SignalStatus.CONFIRMED)
