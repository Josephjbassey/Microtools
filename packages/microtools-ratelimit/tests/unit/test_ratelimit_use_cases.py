import pytest
from microtools_core.adapters.in_memory_event_bus import InMemoryEventBus
from microtools_core.domain.events import DomainEvent
from microtools_ratelimit.application.use_cases import (
    CheckRateLimitUseCase,
    RateLimitExceededError,
)
from microtools_ratelimit.domain.entities import RateLimitDecision, RateLimitRule


class InMemoryRateLimiter:
    def __init__(self) -> None:
        self._counts: dict[str, int] = {}

    def hit(self, key: str, limit: int, window_seconds: int) -> RateLimitDecision:
        count = self._counts.get(key, 0) + 1
        self._counts[key] = count
        return RateLimitDecision(
            allowed=count <= limit,
            remaining=max(0, limit - count),
            limit=limit,
        )


def test_rate_limit_blocks_and_emits_event() -> None:
    limiter = InMemoryRateLimiter()
    bus = InMemoryEventBus()
    events: list[DomainEvent] = []
    bus.subscribe("ratelimit.exceeded", events.append)

    uc = CheckRateLimitUseCase(limiter=limiter, event_bus=bus)
    rule = RateLimitRule(key="otp:u-1", limit=2, window_seconds=60)

    assert uc.execute(rule).remaining == 1
    assert uc.execute(rule).remaining == 0

    with pytest.raises(RateLimitExceededError):
        uc.execute(rule)
    assert len(events) == 1
