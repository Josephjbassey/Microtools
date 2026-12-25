from microtools_core.domain.events import DomainEvent
from microtools_core.ports.event_bus import EventHandler

from microtools_webhooks.application.use_cases import DispatchWebhookUseCase


def make_webhook_event_handler(use_case: DispatchWebhookUseCase) -> EventHandler:
    def handle(event: DomainEvent) -> None:
        use_case.execute(event)

    return handle
