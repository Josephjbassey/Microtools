import pytest
from microtools_core.domain.events import DomainEvent
from microtools_webhooks.adapters.django_repo import DjangoWebhookRepository
from microtools_webhooks.application.use_cases import DispatchWebhookUseCase
from microtools_webhooks.domain.entities import DeliveryStatus, WebhookEndpoint


class StubDispatcher:
    def post(self, url: str, body: bytes, headers: dict[str, str]) -> int:
        return 202


@pytest.mark.django_db
def test_django_webhook_repo_and_dispatch() -> None:
    repo = DjangoWebhookRepository()
    repo.save_endpoint(
        WebhookEndpoint(
            endpoint_id="ep-dj-1",
            url="https://hooks.example.com/events",
            secret="dj-secret",
            event_patterns=("orders.created",),
        )
    )

    deliveries = DispatchWebhookUseCase(repo=repo, dispatcher=StubDispatcher()).execute(
        DomainEvent(name="orders.created", payload={"order_id": "o-1"})
    )

    assert len(deliveries) == 1
    assert deliveries[0].status == DeliveryStatus.DELIVERED
    assert deliveries[0].response_code == 202
    assert len(repo.list_deliveries("ep-dj-1")) == 1
