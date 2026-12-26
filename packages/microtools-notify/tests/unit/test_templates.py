import pytest
from microtools_notify.application.use_cases import (
    RenderAndSendCommand,
    RenderAndSendNotificationUseCase,
    SendNotificationUseCase,
)
from microtools_notify.domain.entities import (
    Notification,
    NotificationChannel,
    NotificationStatus,
)


class StubSender:
    def __init__(self) -> None:
        self.sent: list[Notification] = []

    def send(self, notification: Notification) -> None:
        self.sent.append(notification)


class StubRepo:
    def save(self, notification: Notification) -> Notification:
        return notification

    def list_for_recipient(self, recipient: str, limit: int = 50) -> list[Notification]:
        return []


def test_render_and_send_builtin_template() -> None:
    sender = StubSender()
    send_uc = SendNotificationUseCase(sender=sender, repo=StubRepo())
    render_uc = RenderAndSendNotificationUseCase(sender_use_case=send_uc)

    result = render_uc.execute(
        RenderAndSendCommand(
            recipient="user@example.com",
            channel=NotificationChannel.EMAIL,
            template_name="otp",
            context={"code": "482910", "app_name": "PulseGate"},
        )
    )

    assert result.status == NotificationStatus.SENT
    assert result.subject == "Your verification code: 482910"
    assert "482910" in result.body


def test_render_unknown_template_raises() -> None:
    send_uc = SendNotificationUseCase(sender=StubSender(), repo=StubRepo())
    with pytest.raises(ValueError, match="Unknown notification template"):
        RenderAndSendNotificationUseCase(sender_use_case=send_uc).execute(
            RenderAndSendCommand(
                recipient="user@example.com",
                channel=NotificationChannel.EMAIL,
                template_name="does_not_exist",
                context={},
            )
        )
