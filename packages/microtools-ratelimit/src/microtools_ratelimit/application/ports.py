from typing import Protocol

from microtools_ratelimit.domain.entities import RateLimitDecision


class RateLimiterPort(Protocol):
    def hit(self, key: str, limit: int, window_seconds: int) -> RateLimitDecision: ...
