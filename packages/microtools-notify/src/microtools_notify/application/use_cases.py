from dataclasses import dataclass, replace
from datetime import UTC, datetime
from typing import Any
from uuid import uuid4

from microtools_core.domain.events import DomainEvent
from microtools_core.ports.event_bus import EventBusPort

from microtools_notify.application.ports import (
    NotificationRepositoryPort,
    NotificationSenderPort,
)
from microtools_notify.domain.entities import (
    Notification,
    NotificationChannel,
    NotificationStatus,
)
from microtools_notify.domain.templates import BUILTIN_TEMPLATES


@dataclass(frozen=True)
class SendNotificationCommand:
    recipient: str
    channel: NotificationChannel
    subject: str
    body: str
    metadata: dict[str, Any] | None = None


class SendNotificationUseCase:
    def __init__(
        self,
        sender: NotificationSenderPort,
        repo: NotificationRepositoryPort,
        event_bus: EventBusPort | None = None,
    ) -> None:
        self._sender = sender
        self._repo = repo
        self._event_bus = event_bus

    def execute(self, cmd: SendNotificationCommand) -> Notification:
        notification = Notification(
            notification_id=str(uuid4()),
            recipient=cmd.recipient,
            channel=cmd.channel,
            subject=cmd.subject,
            body=cmd.body,
            status=NotificationStatus.PENDING,
            created_at=datetime.now(UTC),
            metadata=cmd.metadata or {},
        )

        try:
            self._sender.send(notification)
        except Exception:
            failed = replace(notification, status=NotificationStatus.FAILED)
            self._repo.save(failed)
            raise

        sent = replace(notification, status=NotificationStatus.SENT)
        saved = self._repo.save(sent)

        if self._event_bus is not None:
            self._event_bus.publish(
                DomainEvent(
                    name="notify.sent",
                    payload={
                        "notification_id": saved.notification_id,
                        "recipient": saved.recipient,
                        "channel": str(saved.channel),
                    },
                    source_plugin="notify",
                )
            )
        return saved


class ListNotificationsUseCase:
    def __init__(self, repo: NotificationRepositoryPort) -> None:
        self._repo = repo

    def execute(self, recipient: str, limit: int = 50) -> list[Notification]:
        if not recipient.strip():
            raise ValueError("Recipient cannot be empty.")
        if limit <= 0:
            raise ValueError("Limit must be greater than zero.")
        return self._repo.list_for_recipient(recipient=recipient, limit=limit)


@dataclass(frozen=True)
class RenderAndSendCommand:
    recipient: str
    channel: NotificationChannel
    template_name: str
    context: dict[str, str]
    metadata: dict[str, Any] | None = None


class RenderAndSendNotificationUseCase:
    def __init__(self, sender_use_case: SendNotificationUseCase) -> None:
        self._sender_use_case = sender_use_case

    def execute(self, cmd: RenderAndSendCommand) -> Notification:
        template = BUILTIN_TEMPLATES.get(cmd.template_name)
        if template is None:
            raise ValueError(f"Unknown notification template '{cmd.template_name}'.")
        subject, body = template.render(cmd.context)
        return self._sender_use_case.execute(
            SendNotificationCommand(
                recipient=cmd.recipient,
                channel=cmd.channel,
                subject=subject,
                body=body,
                metadata=cmd.metadata,
            )
        )
