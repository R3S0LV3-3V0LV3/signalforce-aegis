from pathlib import Path

from ingestion.parser import DigestDocument


def write_staged_document(document: DigestDocument, staged_dir: Path = Path("data/staged")) -> Path:
    staged_dir.mkdir(parents=True, exist_ok=True)
    target = staged_dir / f"{document.source_path.stem}.md"
    target.write_text(document.body, encoding="utf-8")
    return target
