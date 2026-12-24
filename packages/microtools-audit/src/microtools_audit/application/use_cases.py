from dataclasses import dataclass
from datetime import UTC, datetime
from typing import Any
from uuid import uuid4

from microtools_audit.application.ports import AuditRepositoryPort
from microtools_audit.domain.entities import AuditEntry


@dataclass(frozen=True)
class RecordAuditCommand:
    action: str
    actor_id: str | None = None
    subject_id: str | None = None
    metadata: dict[str, Any] | None = None


class RecordAuditUseCase:
    def __init__(self, repo: AuditRepositoryPort) -> None:
        self._repo = repo

    def execute(self, cmd: RecordAuditCommand) -> AuditEntry:
        entry = AuditEntry(
            entry_id=str(uuid4()),
            action=cmd.action,
            actor_id=cmd.actor_id,
            subject_id=cmd.subject_id,
            metadata=cmd.metadata or {},
            occurred_at=datetime.now(UTC),
        )
        return self._repo.save(entry)


class ListRecentAuditsUseCase:
    def __init__(self, repo: AuditRepositoryPort) -> None:
        self._repo = repo

    def execute(self, limit: int = 50) -> list[AuditEntry]:
        if limit <= 0:
            raise ValueError("Limit must be greater than zero.")
        return self._repo.list_recent(limit=limit)