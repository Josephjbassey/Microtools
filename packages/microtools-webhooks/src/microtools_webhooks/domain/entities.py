from dataclasses import dataclass
from datetime import datetime
from enum import StrEnum


class DeliveryStatus(StrEnum):
    DELIVERED = "delivered"
    FAILED = "failed"


@dataclass(frozen=True)
class WebhookEndpoint:
    endpoint_id: str
    url: str
    secret: str
    event_patterns: tuple[str, ...] = ("*",)
    is_active: bool = True

    def __post_init__(self) -> None:
        if not self.url.strip():
            raise ValueError("Webhook URL cannot be empty.")
        if not self.secret.strip():
            raise ValueError("Webhook secret cannot be empty.")

    def matches(self, event_name: str) -> bool:
        return "*" in self.event_patterns or event_name in self.event_patterns


@dataclass(frozen=True)
class WebhookDelivery:
    delivery_id: str
    endpoint_id: str
    event_id: str
    event_name: str
    status: DeliveryStatus
    response_code: int | None
    delivered_at: datetime
from typing import Any


@dataclass(frozen=True)
class InboundWebhookEvent:
    provider: str
    external_event_id: str
    event_type: str
    payload: dict[str, Any]
    received_at: datetime
