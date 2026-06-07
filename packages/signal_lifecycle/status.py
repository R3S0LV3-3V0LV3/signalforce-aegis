from enum import StrEnum


class SignalStatus(StrEnum):
    FRESH = "fresh"
    VALIDATED = "validated"
    INSTANTIATED = "instantiated"
    CONFIRMED = "confirmed"
    CHALLENGED = "challenged"
    EVOLVED = "evolved"
    ARCHIVED = "archived"


ALLOWED_TRANSITIONS: dict[SignalStatus, set[SignalStatus]] = {
    SignalStatus.FRESH: {SignalStatus.VALIDATED, SignalStatus.ARCHIVED},
    SignalStatus.VALIDATED: {SignalStatus.INSTANTIATED, SignalStatus.ARCHIVED},
    SignalStatus.INSTANTIATED: {
        SignalStatus.CONFIRMED,
        SignalStatus.CHALLENGED,
        SignalStatus.EVOLVED,
        SignalStatus.ARCHIVED,
    },
    SignalStatus.CONFIRMED: {SignalStatus.EVOLVED, SignalStatus.ARCHIVED},
    SignalStatus.CHALLENGED: {SignalStatus.EVOLVED, SignalStatus.ARCHIVED},
    SignalStatus.EVOLVED: {SignalStatus.ARCHIVED},
    SignalStatus.ARCHIVED: set(),
}


def can_transition(source: SignalStatus, target: SignalStatus) -> bool:
    return target in ALLOWED_TRANSITIONS[source]
