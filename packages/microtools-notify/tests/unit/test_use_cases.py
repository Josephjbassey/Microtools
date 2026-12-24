import pytest

from microtools_core.adapters.in_memory_event_bus import InMemoryEventBus
from microtools_core.domain.events import DomainEvent
from microtools_notify.application.use_cases import (
    ListNotificationsUseCase,
    SendNotificationCommand,
    SendNotificationUseCase,
)
from microtools_notify.domain.entities import (
    Notification,
    NotificationChannel,
    NotificationStatus,
)


class FakeSender:
    def __init__(self, should_fail: bool = False) -> None:
        self.sent: list[Notification] = []
        self._should_fail = should_fail

    def send(self, notification: Notification) -> None:
        if self._should_fail:
            raise RuntimeError("SMTP down")
        self.sent.append(notification)


class InMemoryNotificationRepo:
    def __init__(self) -> None:
        self._items: list[Notification] = []

    def save(self, notification: Notification) -> Notification:
        self._items.append(notification)
        return notification

    def list_for_recipient(
        self, recipient: str, limit: int = 50
    ) -> list[Notification]:
        matching = [n for n in self._items if n.recipient == recipient]
        return list(reversed(matching))[:limit]


def test_send_notification_marks_sent_and_emits_event() -> None:
    sender = FakeSender()
    repo = InMemoryNotificationRepo()
    bus = InMemoryEventBus()
    events: list[DomainEvent] = []
    bus.subscribe("notify.sent", events.append)

    use_case = SendNotificationUseCase(sender=sender, repo=repo, event_bus=bus)
    result = use_case.execute(
        SendNotificationCommand(
            recipient="user@example.com",
            channel=NotificationChannel.EMAIL,
            subject="Welcome",
            body="Hello!",
        )
    )

    assert result.status == NotificationStatus.SENT
    assert len(sender.sent) == 1
    assert len(events) == 1
    assert events[0].payload["recipient"] == "user@example.com"


def test_send_notification_failure_persists_failed_status() -> None:
    sender = FakeSender(should_fail=True)
    repo = InMemoryNotificationRepo()
    use_case = SendNotificationUseCase(sender=sender, repo=repo)

    with pytest.raises(RuntimeError, match="SMTP down"):
        use_case.execute(
            SendNotificationCommand(
                recipient="user@example.com",
                channel=NotificationChannel.EMAIL,
                subject="Welcome",
                body="Hello!",
            )
        )

    stored = repo.list_for_recipient("user@example.com")
    assert len(stored) == 1
    assert stored[0].status == NotificationStatus.FAILED


def test_send_notification_rejects_empty_recipient_or_body() -> None:
    use_case = SendNotificationUseCase(
        sender=FakeSender(), repo=InMemoryNotificationRepo()
    )

    with pytest.raises(ValueError, match="recipient"):
        use_case.execute(
            SendNotificationCommand(
                recipient="   ",
                channel=NotificationChannel.IN_APP,
                subject="Hi",
                body="Body",
            )
        )

    with pytest.raises(ValueError, match="body"):
        use_case.execute(
            SendNotificationCommand(
                recipient="user@example.com",
                channel=NotificationChannel.IN_APP,
                subject="Hi",
                body="   ",
            )
        )


def test_list_notifications_for_recipient() -> None:
    repo = InMemoryNotificationRepo()
    send = SendNotificationUseCase(sender=FakeSender(), repo=repo)
    send.execute(
        SendNotificationCommand(
            recipient="a@example.com",
            channel=NotificationChannel.IN_APP,
            subject="1",
            body="First",
        )
    )
    send.execute(
        SendNotificationCommand(
            recipient="b@example.com",
            channel=NotificationChannel.IN_APP,
            subject="2",
            body="Other",
        )
    )

    results = ListNotificationsUseCase(repo=repo).execute("a@example.com")
    assert len(results) == 1
    assert results[0].subject == "1"