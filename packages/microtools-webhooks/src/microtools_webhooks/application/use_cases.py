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
