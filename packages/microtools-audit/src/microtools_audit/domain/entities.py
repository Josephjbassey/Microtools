from dataclasses import dataclass
from datetime import datetime
from typing import Any


@dataclass(frozen=True)
class AuditEntry:
    entry_id: str
    action: str
    actor_id: str | None
    subject_id: str | None
    metadata: dict[str, Any]
    occurred_at: datetime

    def __post_init__(self) -> None:
        if not self.action.strip():
            raise ValueError("Audit action cannot be empty.")