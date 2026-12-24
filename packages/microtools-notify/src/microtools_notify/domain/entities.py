from dataclasses import dataclass, field
from datetime import datetime
from enum import StrEnum
from typing import Any


class NotificationChannel(StrEnum):
    EMAIL = "email"
    IN_APP = "in_app"
    WEBHOOK = "webhook"


class NotificationStatus(StrEnum):
    PENDING = "pending"
    SENT = "sent"
    FAILED = "failed"


@dataclass(frozen=True)
class Notification:
    notification_id: str
    recipient: str
    channel: NotificationChannel
    subject: str
    body: str
    status: NotificationStatus
    created_at: datetime
    metadata: dict[str, Any] = field(default_factory=dict)

    def __post_init__(self) -> None:
        if not self.recipient.strip():
            raise ValueError("Notification recipient cannot be empty.")
        if not self.body.strip():
            raise ValueError("Notification body cannot be empty.")