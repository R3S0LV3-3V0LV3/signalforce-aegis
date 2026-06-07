import sqlite3
from pathlib import Path

from signal_lifecycle.status import SignalStatus, can_transition


class SignalLifecycleStore:
    def __init__(self, path: Path = Path("data/sqlite/signal_lifecycle.db")) -> None:
        self.path = path
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self._init_schema()

    def _connect(self) -> sqlite3.Connection:
        return sqlite3.connect(self.path)

    def _init_schema(self) -> None:
        with self._connect() as conn:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS signals (
                    id TEXT PRIMARY KEY,
                    status TEXT NOT NULL
                )
                """
            )

    def upsert(self, signal_id: str, status: SignalStatus = SignalStatus.FRESH) -> None:
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO signals (id, status) VALUES (?, ?)
                ON CONFLICT(id) DO UPDATE SET status = excluded.status
                """,
                (signal_id, status.value),
            )

    def transition(self, signal_id: str, target: SignalStatus) -> None:
        current = self.get(signal_id)
        if current is None:
            raise KeyError(signal_id)
        if not can_transition(current, target):
            raise ValueError(f"invalid transition: {current.value} -> {target.value}")
        self.upsert(signal_id, target)

    def get(self, signal_id: str) -> SignalStatus | None:
        with self._connect() as conn:
            row = conn.execute("SELECT status FROM signals WHERE id = ?", (signal_id,)).fetchone()
        return SignalStatus(row[0]) if row else None

    def distribution(self) -> dict[SignalStatus, int]:
        counts = {status: 0 for status in SignalStatus}
        with self._connect() as conn:
            rows = conn.execute("SELECT status, COUNT(*) FROM signals GROUP BY status").fetchall()
        for status, count in rows:
            counts[SignalStatus(status)] = count
        return counts
