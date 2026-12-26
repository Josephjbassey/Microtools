from datetime import UTC, datetime
from uuid import uuid4

from microtools_core.adapters.outbox_event_bus import OutboxEventBus
from microtools_core.domain.events import DomainEvent
from microtools_core.ports.outbox import OutboxRecord, OutboxStatus


class InMemoryOutboxStore:
    def __init__(self) -> None:
        self._records: dict[str, OutboxRecord] = {}

    def enqueue(self, event: DomainEvent) -> OutboxRecord:
        rec = OutboxRecord(
            outbox_id=str(uuid4()),
            event=event,
            status=OutboxStatus.PENDING,
            attempts=0,
            created_at=datetime.now(UTC),
        )
        self._records[rec.outbox_id] = rec
        return rec

    def list_pending(self, limit: int = 50) -> list[OutboxRecord]:
        return [
            r for r in self._records.values() if r.status == OutboxStatus.PENDING
        ][:limit]

    def mark_dispatched(self, outbox_id: str) -> None:
        r = self._records[outbox_id]
        self._records[outbox_id] = OutboxRecord(
            outbox_id=r.outbox_id,
            event=r.event,
            status=OutboxStatus.DISPATCHED,
            attempts=r.attempts + 1,
            created_at=r.created_at,
        )

    def mark_failed(self, outbox_id: str, error: str) -> None:
        r = self._records[outbox_id]
        self._records[outbox_id] = OutboxRecord(
            outbox_id=r.outbox_id,
            event=r.event,
            status=OutboxStatus.FAILED,
            attempts=r.attempts + 1,
            created_at=r.created_at,
            last_error=error,
        )


def test_outbox_event_bus_enqueue_drain_and_failure() -> None:
    store = InMemoryOutboxStore()
    bus = OutboxEventBus(store=store)
    seen: list[str] = []

    def flaky(event: DomainEvent) -> None:
        if event.name == "fail.now":
            raise RuntimeError("boom")
        seen.append(event.name)

    bus.subscribe("*", flaky)
    bus.publish(DomainEvent(name="ok.event", payload={}))
    bus.publish(DomainEvent(name="fail.now", payload={}))

    assert len(store.list_pending()) == 2
    assert bus.drain() == 1
    assert seen == ["ok.event"]
    assert store.list_pending() == []
    statuses = {r.event.name: r.status for r in store._records.values()}
    assert statuses["ok.event"] == OutboxStatus.DISPATCHED
    assert statuses["fail.now"] == OutboxStatus.FAILED
