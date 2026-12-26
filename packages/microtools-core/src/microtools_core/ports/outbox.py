from dataclasses import dataclass
from datetime import datetime
from enum import StrEnum
from typing import Any, Protocol

from microtools_core.domain.events import DomainEvent


class OutboxStatus(StrEnum):
    PENDING = "pending"
    DISPATCHED = "dispatched"
    FAILED = "failed"


@dataclass(frozen=True)
class OutboxRecord:
    outbox_id: str
    event: DomainEvent
    status: OutboxStatus
    attempts: int
    created_at: datetime
    last_error: str = ""
    payload_snapshot: dict[str, Any] | None = None


class OutboxStorePort(Protocol):
    def enqueue(self, event: DomainEvent) -> OutboxRecord: ...

    def list_pending(self, limit: int = 50) -> list[OutboxRecord]: ...

    def mark_dispatched(self, outbox_id: str) -> None: ...

    def mark_failed(self, outbox_id: str, error: str) -> None: ...
