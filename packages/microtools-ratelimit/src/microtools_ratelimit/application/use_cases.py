from microtools_core.domain.events import DomainEvent
from microtools_core.ports.event_bus import EventBusPort

from microtools_ratelimit.application.ports import RateLimiterPort
from microtools_ratelimit.domain.entities import RateLimitDecision, RateLimitRule


class RateLimitExceededError(Exception):
    """Raised when a contextual rate limit is exceeded."""


class CheckRateLimitUseCase:
    def __init__(
        self,
        limiter: RateLimiterPort,
        event_bus: EventBusPort | None = None,
    ) -> None:
        self._limiter = limiter
        self._event_bus = event_bus

    def execute(self, rule: RateLimitRule, raise_on_limit: bool = True) -> RateLimitDecision:
        decision = self._limiter.hit(rule.key, rule.limit, rule.window_seconds)
        if not decision.allowed:
            if self._event_bus is not None:
                self._event_bus.publish(
                    DomainEvent(
                        name="ratelimit.exceeded",
                        payload={"key": rule.key, "limit": rule.limit},
                        source_plugin="ratelimit",
                    )
                )
            if raise_on_limit:
                raise RateLimitExceededError(f"Rate limit exceeded for '{rule.key}'.")
        return decision
