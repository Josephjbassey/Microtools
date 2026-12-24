from microtools_core.adapters.in_memory_event_bus import InMemoryEventBus
from microtools_core.domain.events import DomainEvent


def test_exact_dispatch() -> None:
    bus = InMemoryEventBus()
    received: list[DomainEvent] = []
    bus.subscribe("auth.user_registered", received.append)

    event = DomainEvent(name="auth.user_registered", payload={"user_id": "1"})
    bus.publish(event)
    bus.publish(DomainEvent(name="other.event", payload={}))

    assert received == [event]


def test_wildcard_dispatch() -> None:
    bus = InMemoryEventBus()
    received: list[str] = []
    bus.subscribe("*", lambda e: received.append(e.name))

    bus.publish(DomainEvent(name="a.one", payload={}))
    bus.publish(DomainEvent(name="b.two", payload={}))

    assert received == ["a.one", "b.two"]


def test_multiple_handlers() -> None:
    bus = InMemoryEventBus()
    calls: list[str] = []
    bus.subscribe("ping", lambda _: calls.append("h1"))
    bus.subscribe("ping", lambda _: calls.append("h2"))

    bus.publish(DomainEvent(name="ping", payload={}))

    assert calls == ["h1", "h2"]


def test_publish_with_no_subscribers_is_noop() -> None:
    bus = InMemoryEventBus()
    bus.publish(DomainEvent(name="nobody.listening", payload={}))