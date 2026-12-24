from microtools_core.domain.events import DomainEvent
from microtools_core.ports.event_bus import EventHandler

from microtools_notify.application.use_cases import (
    SendNotificationCommand,
    SendNotificationUseCase,
)
from microtools_notify.domain.entities import NotificationChannel


def make_welcome_notification_handler(
    use_case: SendNotificationUseCase,
) -> EventHandler:
    """Build an event handler that sends a welcome email on user registration."""

    def handle(event: DomainEvent) -> None:
        email = event.payload.get("email")
        if not isinstance(email, str) or not email.strip():
            return
        use_case.execute(
            SendNotificationCommand(
                recipient=email,
                channel=NotificationChannel.EMAIL,
                subject="Welcome!",
                body="Thanks for registering.",
                metadata={"event_id": event.event_id, "source": event.source_plugin},
            )
        )

    return handle
