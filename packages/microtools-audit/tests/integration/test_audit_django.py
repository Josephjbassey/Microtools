from datetime import UTC, datetime
from uuid import uuid4

import pytest
from django.test import Client
from microtools_audit.adapters.django_repo import DjangoAuditRepository
from microtools_audit.django_app.models import AuditLog
from microtools_audit.domain.entities import AuditEntry
from microtools_core.domain.events import DomainEvent
from microtools_core.runtime import get_event_bus


@pytest.mark.django_db
def test_django_repo_save_and_list_recent() -> None:
    repo = DjangoAuditRepository()
    entry = AuditEntry(
        entry_id=str(uuid4()),
        action="user.login",
        actor_id="user-1",
        subject_id="user-1",
        metadata={"ip": "127.0.0.1"},
        occurred_at=datetime.now(UTC),
    )

    saved = repo.save(entry)
    recent = repo.list_recent(limit=10)

    assert saved.entry_id == entry.entry_id
    assert len(recent) == 1
    assert recent[0].action == "user.login"


@pytest.mark.django_db
def test_event_bus_creates_audit_log() -> None:
    event = DomainEvent(
        name="auth.user_registered",
        payload={"actor_id": "u-42", "subject_id": "u-42"},
        source_plugin="auth",
    )

    get_event_bus().publish(event)

    log = AuditLog.objects.get(action="auth.user_registered")
    assert log.actor_id == "u-42"
    assert log.metadata["source_plugin"] == "auth"


@pytest.mark.django_db
def test_recent_endpoint_returns_json(client: Client) -> None:
    get_event_bus().publish(
        DomainEvent(name="billing.invoice_paid", payload={"actor_id": "u-7"})
    )

    response = client.get("/audit/recent/")

    assert response.status_code == 200
    data = response.json()
    assert len(data["results"]) == 1
    assert data["results"][0]["action"] == "billing.invoice_paid"