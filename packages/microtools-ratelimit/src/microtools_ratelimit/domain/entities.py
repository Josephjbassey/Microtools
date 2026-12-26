from dataclasses import dataclass


@dataclass(frozen=True)
class RateLimitRule:
    key: str
    limit: int
    window_seconds: int

    def __post_init__(self) -> None:
        if not self.key.strip():
            raise ValueError("RateLimitRule key cannot be empty.")
        if self.limit <= 0:
            raise ValueError("RateLimitRule limit must be positive.")
        if self.window_seconds <= 0:
            raise ValueError("RateLimitRule window_seconds must be positive.")


@dataclass(frozen=True)
class RateLimitDecision:
    allowed: bool
    remaining: int
    limit: int
