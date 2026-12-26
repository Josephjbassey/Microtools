import pytest
from microtools_core.adapters.in_memory_event_bus import InMemoryEventBus
from microtools_core.domain.events import DomainEvent
from microtools_webhooks.application.use_cases import (
    IngestInboundWebhookCommand,
    IngestInboundWebhookUseCase,
    sign_payload,
)
from microtools_webhooks.domain.entities import InboundWebhookEvent


class InMemoryInboundRepo:
    def __init__(self) -> None:
        self._seen: set[tuple[str, str]] = set()

    def record_once(self, event: InboundWebhookEvent) -> bool:
        key = (event.provider, event.external_event_id)
        if key in self._seen:
            return False
        self._seen.add(key)
        return True


def test_inbound_webhook_deduplicates_and_verifies_signature() -> None:
    repo = InMemoryInboundRepo()
    bus = InMemoryEventBus()
    events: list[DomainEvent] = []
    bus.subscribe("*", events.append)

    raw = b'{"amount": 2900}'
    sig = f"sha256={sign_payload('whsec_123', raw)}"
    cmd = IngestInboundWebhookCommand(
        provider="stripe",
        external_event_id="evt_1",
        event_type="invoice.paid",
        raw_body=raw,
        signature=sig,
        secret="whsec_123",
        payload={"amount": 2900},
    )

    uc = IngestInboundWebhookUseCase(repo=repo, event_bus=bus)
    assert uc.execute(cmd) is True
    assert uc.execute(cmd) is False  # duplicate safely ignored
    assert len(events) == 1
    assert events[0].name == "webhooks.inbound.stripe.invoice.paid"

    bad_cmd = IngestInboundWebhookCommand(
        provider="stripe",
        external_event_id="evt_2",
        event_type="invoice.paid",
        raw_body=raw,
        signature="sha256=wrong",
        secret="whsec_123",
        payload={},
    )
    with pytest.raises(PermissionError, match="Invalid inbound webhook signature"):
        uc.execute(bad_cmd)
