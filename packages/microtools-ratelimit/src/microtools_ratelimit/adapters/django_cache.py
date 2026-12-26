from django.core.cache import cache

from microtools_ratelimit.domain.entities import RateLimitDecision


class DjangoCacheRateLimiter:
    """Fixed-window rate limiter backed by Django's configured cache (LocMem or Redis)."""

    def hit(self, key: str, limit: int, window_seconds: int) -> RateLimitDecision:
        cache_key = f"mt_rl:{key}"
        added = cache.add(cache_key, 1, timeout=window_seconds)
        count = 1 if added else int(cache.incr(cache_key))
        allowed = count <= limit
        remaining = max(0, limit - count)
        return RateLimitDecision(allowed=allowed, remaining=remaining, limit=limit)
