import hashlib
import hmac
import json
from datetime import UTC, datetime
from uuid import uuid4

from microtools_core.domain.events import DomainEvent

from microtools_webhooks.application.ports import (
    HttpDispatcherPort,
    WebhookRepositoryPort,
)
from microtools_webhooks.domain.entities import DeliveryStatus, WebhookDelivery


def sign_payload(secret: str, body: bytes) -> str:
    return hmac.new(secret.encode("utf-8"), body, hashlib.sha256).hexdigest()


class DispatchWebhookUseCase:
    def __init__(
        self,
        repo: WebhookRepositoryPort,
        dispatcher: HttpDispatcherPort,
    ) -> None:
        self._repo = repo
        self._dispatcher = dispatcher

    def execute(self, event: DomainEvent) -> list[WebhookDelivery]:
        endpoints = [
            ep for ep in self._repo.list_active_endpoints() if ep.matches(event.name)
        ]
        if not endpoints:
            return []

        body = json.dumps(
            {
                "event_id": event.event_id,
                "name": event.name,
                "payload": event.payload,
                "occurred_at": event.occurred_at.isoformat(),
                "source_plugin": event.source_plugin,
            },
            sort_keys=True,
        ).encode("utf-8")

        deliveries: list[WebhookDelivery] = []
        for ep in endpoints:
            signature = sign_payload(ep.secret, body)
            headers = {
                "Content-Type": "application/json",
                "X-Microtools-Event": event.name,
                "X-Microtools-Signature": f"sha256={signature}",
            }
            status_code: int | None = None
            status = DeliveryStatus.FAILED
            try:
                status_code = self._dispatcher.post(ep.url, body, headers)
                if 200 <= status_code < 300:
                    status = DeliveryStatus.DELIVERED
            except Exception:  # noqa: BLE001 - any transport failure records FAILED delivery
                status = DeliveryStatus.FAILED

            deliveries.append(
                self._repo.save_delivery(
                    WebhookDelivery(
                        delivery_id=str(uuid4()),
                        endpoint_id=ep.endpoint_id,
                        event_id=event.event_id,
                        event_name=event.name,
                        status=status,
                        response_code=status_code,
                        delivered_at=datetime.now(UTC),
                    )
                )
            )
        return deliveries
from dataclasses import dataclass
from typing import Any

from microtools_core.ports.event_bus import EventBusPort

from microtools_webhooks.application.ports import InboundWebhookRepositoryPort
from microtools_webhooks.domain.entities import InboundWebhookEvent


@dataclass(frozen=True)
class IngestInboundWebhookCommand:
    provider: str
    external_event_id: str
    event_type: str
    raw_body: bytes
    signature: str
    secret: str
    payload: dict[str, Any]


class IngestInboundWebhookUseCase:
    """Verify HMAC signature and deduplicate inbound webhooks atomically."""

    def __init__(
        self,
        repo: InboundWebhookRepositoryPort,
        event_bus: EventBusPort | None = None,
    ) -> None:
        self._repo = repo
        self._event_bus = event_bus

    def execute(self, cmd: IngestInboundWebhookCommand) -> bool:
        expected = sign_payload(cmd.secret, cmd.raw_body)
        provided = cmd.signature.removeprefix("sha256=")
        if not hmac.compare_digest(expected, provided):
            raise PermissionError("Invalid inbound webhook signature.")

        is_new = self._repo.record_once(
            InboundWebhookEvent(
                provider=cmd.provider,
                external_event_id=cmd.external_event_id,
                event_type=cmd.event_type,
                payload=cmd.payload,
                received_at=datetime.now(UTC),
            )
        )
        if not is_new:
            return False

        if self._event_bus is not None:
            self._event_bus.publish(
                DomainEvent(
                    name=f"webhooks.inbound.{cmd.provider}.{cmd.event_type}",
                    payload={
                        "external_event_id": cmd.external_event_id,
                        **cmd.payload,
                    },
                    source_plugin="webhooks",
                )
            )
        return True
