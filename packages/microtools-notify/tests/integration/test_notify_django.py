import pytest
from django.core import mail
from django.test import Client
from microtools_audit.django_app.models import AuditLog
from microtools_core.domain.events import DomainEvent
from microtools_core.runtime import get_event_bus
from microtools_notify.adapters.django_email import DjangoEmailSender
from microtools_notify.adapters.django_repo import DjangoNotificationRepository
from microtools_notify.application.use_cases import (
    SendNotificationCommand,
    SendNotificationUseCase,
)
from microtools_notify.django_app.models import NotificationLog
from microtools_notify.domain.entities import NotificationChannel, NotificationStatus


@pytest.mark.django_db
def test_send_notification_with_django_adapters() -> None:
    use_case = SendNotificationUseCase(
        sender=DjangoEmailSender(),
        repo=DjangoNotificationRepository(),
        event_bus=get_event_bus(),
    )

    result = use_case.execute(
        SendNotificationCommand(
            recipient="user@example.com",
            channel=NotificationChannel.EMAIL,
            subject="Hello",
            body="Welcome aboard!",
        )
    )

    assert result.status == NotificationStatus.SENT
    assert len(mail.outbox) == 1
    assert mail.outbox[0].to == ["user@example.com"]
    assert NotificationLog.objects.filter(notification_id=result.notification_id).exists()


@pytest.mark.django_db
def test_cross_plugin_coupling_auth_event_triggers_notify_and_audit() -> None:
    get_event_bus().publish(
        DomainEvent(
            name="auth.user_registered",
            payload={"email": "coupled@example.com", "actor_id": "u-42"},
            source_plugin="auth",
        )
    )

    assert len(mail.outbox) == 1
    assert mail.outbox[0].to == ["coupled@example.com"]
    assert NotificationLog.objects.filter(recipient="coupled@example.com").exists()

    actions = list(AuditLog.objects.values_list("action", flat=True))
    assert "auth.user_registered" in actions
    assert "notify.sent" in actions


@pytest.mark.django_db
def test_recipient_endpoint_returns_json_and_blocks_idor(client: Client) -> None:
    from django.contrib.auth.models import User

    owner = User.objects.create_user(username="api", email="api@example.com", password="pw")
    other = User.objects.create_user(username="other", email="other@example.com", password="pw")

    use_case = SendNotificationUseCase(
        sender=DjangoEmailSender(),
        repo=DjangoNotificationRepository(),
    )
    use_case.execute(
        SendNotificationCommand(
            recipient="api@example.com",
            channel=NotificationChannel.EMAIL,
            subject="API Test",
            body="Hello from endpoint test",
        )
    )

    assert client.get("/notify/recipient/?recipient=api@example.com").status_code == 401

    client.force_login(other)
    assert client.get("/notify/recipient/?recipient=api@example.com").status_code == 403

    client.force_login(owner)
    response = client.get("/notify/recipient/?recipient=api@example.com")
    assert response.status_code == 200
    data = response.json()
    assert len(data["notifications"]) == 1
    assert data["notifications"][0]["recipient"] == "api@example.com"
