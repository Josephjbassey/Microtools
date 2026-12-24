from collections.abc import Callable
from typing import Protocol

from microtools_core.domain.events import DomainEvent

EventHandler = Callable[[DomainEvent], None]


class EventBusPort(Protocol):
    def publish(self, event: DomainEvent) -> None: ...

    def subscribe(self, event_name: str, handler: EventHandler) -> None: ...