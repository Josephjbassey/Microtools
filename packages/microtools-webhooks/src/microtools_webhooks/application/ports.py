from typing import Protocol

from microtools_webhooks.domain.entities import WebhookDelivery, WebhookEndpoint


class HttpDispatcherPort(Protocol):
    def post(self, url: str, body: bytes, headers: dict[str, str]) -> int: ...


class WebhookRepositoryPort(Protocol):
    def save_endpoint(self, endpoint: WebhookEndpoint) -> WebhookEndpoint: ...

    def list_active_endpoints(self) -> list[WebhookEndpoint]: ...

    def save_delivery(self, delivery: WebhookDelivery) -> WebhookDelivery: ...

    def list_deliveries(self, endpoint_id: str, limit: int = 50) -> list[WebhookDelivery]: ...
from microtools_webhooks.domain.entities import InboundWebhookEvent


class InboundWebhookRepositoryPort(Protocol):
    def record_once(self, event: InboundWebhookEvent) -> bool: ...
