from collections import defaultdict
from concurrent.futures import Future, ThreadPoolExecutor

from microtools_core.domain.events import DomainEvent
from microtools_core.ports.event_bus import EventHandler


class AsyncTaskEventBus:
    """Non-blocking EventBusPort adapter backed by a ThreadPoolExecutor."""

    def __init__(self, max_workers: int = 4) -> None:
        self._handlers: dict[str, list[EventHandler]] = defaultdict(list)
        self._executor = ThreadPoolExecutor(max_workers=max_workers)
        self._futures: list[Future[None]] = []

    def subscribe(self, event_name: str, handler: EventHandler) -> None:
        self._handlers[event_name].append(handler)

    def publish(self, event: DomainEvent) -> None:
        handlers = [
            *self._handlers.get(event.name, ()),
            *self._handlers.get("*", ()),
        ]
        for handler in handlers:
            self._futures.append(self._executor.submit(handler, event))

    def flush(self) -> None:
        """Wait for all pending background handler tasks to complete."""
        pending = list(self._futures)
        self._futures.clear()
        for future in pending:
            future.result()

    def shutdown(self, wait: bool = True) -> None:
        self._executor.shutdown(wait=wait)
