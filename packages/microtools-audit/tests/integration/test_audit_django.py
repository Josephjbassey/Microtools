import pytest
from django.contrib.auth.models import User
from django.test import Client
from microtools_audit.adapters.django_repo import DjangoAuditRepository
from microtools_audit.application.use_cases import (
    RecordAuditCommand,
    RecordAuditUseCase,
)
from microtools_audit.django_app.models import AuditLog
from microtools_core.domain.events import DomainEvent
from microtools_core.runtime import get_event_bus


@pytest.mark.django_db
def test_django_repo_save_and_list_recent() -> None:
    repo = DjangoAuditRepository()
    use_case = RecordAuditUseCase(repo=repo)

    saved = use_case.execute(
        RecordAuditCommand(action="user.login", actor_id="u-1", metadata={"ip": "127.0.0.1"})
    )

    recent = repo.list_recent(limit=10)
    assert len(recent) == 1
    assert recent[0].entry_id == saved.entry_id
    assert recent[0].action == "user.login"


@pytest.mark.django_db
def test_event_bus_creates_audit_log() -> None:
    event = DomainEvent(
        name="auth.user_registered",
        payload={"actor_id": "u-42", "subject_id": "u-42"},
        source_plugin="auth",
    )

    get_event_bus().publish(event)

    assert AuditLog.objects.filter(action="auth.user_registered", actor_id="u-42").exists()


@pytest.mark.django_db
def test_recent_endpoint_requires_staff_and_returns_json(client: Client) -> None:
    RecordAuditUseCase(repo=DjangoAuditRepository()).execute(
        RecordAuditCommand(action="billing.invoice_paid", actor_id="u-9")
    )

    assert client.get("/audit/recent/").status_code == 401

    regular = User.objects.create_user(username="reg", password="pw")
    client.force_login(regular)
    assert client.get("/audit/recent/").status_code == 403

    staff = User.objects.create_user(username="staff", password="pw", is_staff=True)
    client.force_login(staff)
    response = client.get("/audit/recent/")
    assert response.status_code == 200
    payload = response.json()
    assert len(payload["results"]) == 1
    assert payload["results"][0]["action"] == "billing.invoice_paid"

    assert client.get("/audit/recent/?limit=abc").status_code == 400
    assert client.get("/audit/recent/?limit=0").status_code == 400


@pytest.mark.django_db
def test_audit_redacts_sensitive_payload_fields() -> None:
    get_event_bus().publish(
        DomainEvent(
            name="auth.magic_link_requested",
            payload={"email": "a@b.com", "raw_token": "super-secret-token", "code": "123456"},
            source_plugin="auth",
        )
    )
    entry = AuditLog.objects.get(action="auth.magic_link_requested")
    assert entry.metadata["raw_token"] == "[REDACTED]"
    assert entry.metadata["code"] == "[REDACTED]"
    assert entry.metadata["email"] == "a@b.com"
