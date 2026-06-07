from pathlib import Path


def keyword_search(root: Path, query: str) -> list[Path]:
    matches: list[Path] = []
    for path in root.rglob("*"):
        if path.is_file() and query.lower() in path.read_text(errors="ignore").lower():
            matches.append(path)
    return matches
