import pytest
from microtools_audit.application.use_cases import (
    ListRecentAuditsUseCase,
    RecordAuditCommand,
    RecordAuditUseCase,
)
from microtools_audit.domain.entities import AuditEntry


class InMemoryAuditRepository:
    def __init__(self) -> None:
        self._entries: list[AuditEntry] = []

    def save(self, entry: AuditEntry) -> AuditEntry:
        self._entries.append(entry)
        return entry

    def list_recent(self, limit: int = 50) -> list[AuditEntry]:
        return list(reversed(self._entries))[:limit]


def test_record_audit_entry() -> None:
    repo = InMemoryAuditRepository()
    use_case = RecordAuditUseCase(repo=repo)

    entry = use_case.execute(
        RecordAuditCommand(
            action="user.login",
            actor_id="user-1",
            subject_id="session-9",
            metadata={"ip": "127.0.0.1"},
        )
    )

    assert entry.entry_id
    assert entry.action == "user.login"
    assert entry.actor_id == "user-1"
    assert entry.metadata == {"ip": "127.0.0.1"}


def test_record_audit_rejects_empty_action() -> None:
    repo = InMemoryAuditRepository()
    use_case = RecordAuditUseCase(repo=repo)

    with pytest.raises(ValueError, match="cannot be empty"):
        use_case.execute(RecordAuditCommand(action="   "))


def test_list_recent_audits_returns_newest_first() -> None:
    repo = InMemoryAuditRepository()
    record = RecordAuditUseCase(repo=repo)
    list_recent = ListRecentAuditsUseCase(repo=repo)

    first = record.execute(RecordAuditCommand(action="first"))
    second = record.execute(RecordAuditCommand(action="second"))

    results = list_recent.execute(limit=1)
    assert results == [second]
    assert list_recent.execute(limit=10) == [second, first]


def test_list_recent_audits_rejects_non_positive_limit() -> None:
    repo = InMemoryAuditRepository()
    list_recent = ListRecentAuditsUseCase(repo=repo)

    with pytest.raises(ValueError, match="greater than zero"):
        list_recent.execute(limit=0)