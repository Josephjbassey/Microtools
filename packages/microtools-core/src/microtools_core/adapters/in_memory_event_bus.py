from collections import defaultdict

from microtools_core.domain.events import DomainEvent
from microtools_core.ports.event_bus import EventHandler


class InMemoryEventBus:
    def __init__(self) -> None:
        self._handlers: dict[str, list[EventHandler]] = defaultdict(list)

    def subscribe(self, event_name: str, handler: EventHandler) -> None:
        self._handlers[event_name].append(handler)

    def publish(self, event: DomainEvent) -> None:
        for handler in self._handlers.get(event.name, ()):
            handler(event)
        for handler in self._handlers.get("*", ()):
            handler(event)