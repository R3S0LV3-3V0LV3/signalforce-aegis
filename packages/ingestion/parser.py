from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class DigestDocument:
    source_path: Path
    title: str
    body: str
    sections: tuple[str, ...]


def parse_digest(path: Path) -> DigestDocument:
    body = path.read_text(encoding="utf-8")
    title = path.stem
    sections = tuple(
        line.removeprefix("#").strip()
        for line in body.splitlines()
        if line.startswith("#")
    )
    if sections:
        title = sections[0]
    return DigestDocument(source_path=path, title=title, body=body, sections=sections)
