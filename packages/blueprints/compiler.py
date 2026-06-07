from dataclasses import dataclass

from signals.extractor import ExtractedSignal

from blueprints.experiment_card import ExperimentCard


@dataclass(frozen=True)
class Blueprint:
    title: str
    claims: tuple[str, ...]
    experiment_cards: tuple[ExperimentCard, ...]


def compile_blueprint(signals: list[ExtractedSignal]) -> Blueprint:
    cards = tuple(
        ExperimentCard(
            id=f"exp-{index + 1:03d}",
            title=signal.title,
            objective=f"Validate signal: {signal.title}",
            success_metric="Evidence-backed outcome recorded",
        )
        for index, signal in enumerate(signals[:5])
    )
    claims = tuple(signal.title for signal in signals[:5])
    return Blueprint(title="Bootstrap Blueprint", claims=claims, experiment_cards=cards)
