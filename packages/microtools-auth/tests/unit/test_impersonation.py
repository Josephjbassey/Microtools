import pytest
from microtools_auth.application.use_cases import (
    StartImpersonationUseCase,
    StopImpersonationUseCase,
)
from microtools_core.adapters.in_memory_event_bus import InMemoryEventBus
from microtools_core.domain.events import DomainEvent


def test_impersonation_emits_audit_events_and_blocks_self() -> None:
    bus = InMemoryEventBus()
    events: list[DomainEvent] = []
    bus.subscribe("*", events.append)

    session = StartImpersonationUseCase(event_bus=bus).execute(
        impersonator_id="admin-1", target_id="cust-9", read_only=True
    )
    assert session.read_only is True
    StopImpersonationUseCase(event_bus=bus).execute("admin-1", "cust-9")

    assert [e.name for e in events] == [
        "auth.impersonation_started",
        "auth.impersonation_stopped",
    ]
    assert events[0].payload["actor_id"] == "admin-1"
    assert events[0].payload["subject_id"] == "cust-9"

    with pytest.raises(ValueError, match="yourself"):
        StartImpersonationUseCase().execute("admin-1", "admin-1")
