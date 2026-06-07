from dataclasses import dataclass
from datetime import UTC, datetime
from enum import StrEnum


class TaskStatus(StrEnum):
    QUEUED = "queued"
    RUNNING = "running"
    SUCCEEDED = "succeeded"
    FAILED = "failed"
    CANCELLED = "cancelled"


@dataclass(frozen=True)
class TaskHandle:
    id: str
    status: TaskStatus
    created_at: datetime


def new_task_handle(task_id: str) -> TaskHandle:
    return TaskHandle(id=task_id, status=TaskStatus.QUEUED, created_at=datetime.now(UTC))
