from dataclasses import FrozenInstanceError
from datetime import UTC, datetime

import pytest
from microtools_core.domain.events import DomainEvent


def test_event_defaults() -> None:
    event = DomainEvent(name="audit.recorded", payload={"id": "1"})

    assert event.event_id
    assert isinstance(event.occurred_at, datetime)
    assert event.occurred_at.tzinfo == UTC
    assert event.source_plugin == ""


def test_event_is_immutable() -> None:
    event = DomainEvent(name="audit.recorded", payload={"id": "1"})

    with pytest.raises(FrozenInstanceError):
        event.name = "other"  # type: ignore[misc]


def test_empty_event_name_raises() -> None:
    with pytest.raises(ValueError, match="cannot be empty"):
        DomainEvent(name="   ", payload={})