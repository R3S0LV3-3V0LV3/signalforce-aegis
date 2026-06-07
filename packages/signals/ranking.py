from signals.extractor import ExtractedSignal


def rank_signals(signals: list[ExtractedSignal]) -> list[ExtractedSignal]:
    return sorted(signals, key=lambda signal: (-signal.confidence, signal.title))
