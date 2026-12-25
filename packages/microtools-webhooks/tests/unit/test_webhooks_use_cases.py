from microtools_core.domain.events import DomainEvent
from microtools_webhooks.application.use_cases import (
    DispatchWebhookUseCase,
    sign_payload,
)
from microtools_webhooks.domain.entities import (
    DeliveryStatus,
    WebhookDelivery,
    WebhookEndpoint,
)


class FakeDispatcher:
    def __init__(self, status_code: int = 200) -> None:
        self.status_code = status_code
        self.calls: list[tuple[str, bytes, dict[str, str]]] = []

    def post(self, url: str, body: bytes, headers: dict[str, str]) -> int:
        self.calls.append((url, body, headers))
        return self.status_code


class InMemoryWebhookRepo:
    def __init__(self) -> None:
        self._endpoints: list[WebhookEndpoint] = []
        self._deliveries: list[WebhookDelivery] = []

    def save_endpoint(self, endpoint: WebhookEndpoint) -> WebhookEndpoint:
        self._endpoints.append(endpoint)
        return endpoint

    def list_active_endpoints(self) -> list[WebhookEndpoint]:
        return [e for e in self._endpoints if e.is_active]

    def save_delivery(self, delivery: WebhookDelivery) -> WebhookDelivery:
        self._deliveries.append(delivery)
        return delivery

    def list_deliveries(self, endpoint_id: str, limit: int = 50) -> list[WebhookDelivery]:
        return [d for d in self._deliveries if d.endpoint_id == endpoint_id][:limit]


def test_dispatch_webhook_signs_and_records_delivery() -> None:
    repo = InMemoryWebhookRepo()
    repo.save_endpoint(
        WebhookEndpoint(
            endpoint_id="ep-1",
            url="https://example.com/hook",
            secret="top-secret",
            event_patterns=("auth.login_succeeded",),
        )
    )
    dispatcher = FakeDispatcher(status_code=200)
    event = DomainEvent(name="auth.login_succeeded", payload={"email": "a@b.com"})

    deliveries = DispatchWebhookUseCase(repo=repo, dispatcher=dispatcher).execute(event)
    assert len(deliveries) == 1
    assert deliveries[0].status == DeliveryStatus.DELIVERED
    url, body, headers = dispatcher.calls[0]
    assert url == "https://example.com/hook"
    assert headers["X-Microtools-Signature"] == f"sha256={sign_payload('top-secret', body)}"
