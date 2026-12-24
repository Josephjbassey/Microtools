from microtools_audit.django_app.models import AuditLog
from microtools_audit.domain.entities import AuditEntry


class DjangoAuditRepository:
    def save(self, entry: AuditEntry) -> AuditEntry:
        row = AuditLog.objects.create(
            entry_id=entry.entry_id,
            action=entry.action,
            actor_id=entry.actor_id,
            subject_id=entry.subject_id,
            metadata=entry.metadata,
            occurred_at=entry.occurred_at,
        )
        return self._to_entity(row)

    def list_recent(self, limit: int = 50) -> list[AuditEntry]:
        rows = AuditLog.objects.all()[:limit]
        return [self._to_entity(row) for row in rows]

    @staticmethod
    def _to_entity(row: AuditLog) -> AuditEntry:
        return AuditEntry(
            entry_id=row.entry_id,
            action=row.action,
            actor_id=row.actor_id,
            subject_id=row.subject_id,
            metadata=row.metadata,
            occurred_at=row.occurred_at,
        )