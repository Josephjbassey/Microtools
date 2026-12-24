from typing import Protocol

from microtools_audit.domain.entities import AuditEntry


class AuditRepositoryPort(Protocol):
    def save(self, entry: AuditEntry) -> AuditEntry: ...

    def list_recent(self, limit: int = 50) -> list[AuditEntry]: ...