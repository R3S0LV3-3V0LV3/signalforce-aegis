from dataclasses import dataclass

from ingestion.parser import DigestDocument


@dataclass(frozen=True)
class ExtractedSignal:
    title: str
    evidence: str
    confidence: float


def extract_signals(document: DigestDocument) -> list[ExtractedSignal]:
    headings = document.sections or (document.title,)
    return [
        ExtractedSignal(title=heading, evidence=document.source_path.as_posix(), confidence=0.5)
        for heading in headings[:5]
    ]
