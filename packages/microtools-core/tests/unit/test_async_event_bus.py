import threading

from microtools_core.adapters.async_event_bus import AsyncTaskEventBus
from microtools_core.domain.events import DomainEvent


def test_async_event_bus_dispatches_in_background() -> None:
    bus = AsyncTaskEventBus(max_workers=2)
    received: list[str] = []
    lock = threading.Lock()

    def handler(event: DomainEvent) -> None:
        with lock:
            received.append(event.name)

    bus.subscribe("orders.paid", handler)
    bus.subscribe("*", handler)
    bus.publish(DomainEvent(name="orders.paid", payload={"id": "1"}))
    bus.flush()
    bus.shutdown()

    assert received == ["orders.paid", "orders.paid"]
