from collections import defaultdict

from microtools_core.domain.events import DomainEvent
from microtools_core.ports.event_bus import EventHandler
from microtools_core.ports.outbox import OutboxStorePort


class OutboxEventBus:
    """Zero-Redis durable EventBusPort backed by an OutboxStorePort."""

    def __init__(self, store: OutboxStorePort) -> None:
        self._store = store
        self._handlers: dict[str, list[EventHandler]] = defaultdict(list)

    def subscribe(self, event_name: str, handler: EventHandler) -> None:
        self._handlers[event_name].append(handler)

    def publish(self, event: DomainEvent) -> None:
        self._store.enqueue(event)

    def drain(self, limit: int = 50) -> int:
        processed = 0
        for record in self._store.list_pending(limit=limit):
            handlers = [
                *self._handlers.get(record.event.name, ()),
                *self._handlers.get("*", ()),
            ]
            try:
                for handler in handlers:
                    handler(record.event)
                self._store.mark_dispatched(record.outbox_id)
                processed += 1
            except Exception as exc:  # noqa: BLE001 - persist error for retry/dead-letter
                self._store.mark_failed(record.outbox_id, str(exc))
        return processed
