# microtools-ratelimit

Contextual rate limiting and free-tier abuse guard backed by Django's cache (LocMem or Redis).

## Installation & Setup
```bash
pip install microtools-ratelimit
```
```python
INSTALLED_APPS = [..., "microtools_ratelimit.django_app"]
```

## Use Cases & Functions

### `CheckRateLimitUseCase(limiter: RateLimiterPort, event_bus=None)`
Enforces `RateLimitRule(key, limit, window_seconds)` per user, org, IP, or API key. Emits `ratelimit.exceeded` and raises `RateLimitExceededError` when exceeded.
```python
from microtools_ratelimit.adapters.django_cache import DjangoCacheRateLimiter
from microtools_ratelimit.application.use_cases import CheckRateLimitUseCase
from microtools_ratelimit.domain.entities import RateLimitRule

CheckRateLimitUseCase(DjangoCacheRateLimiter(), get_event_bus()).execute(
    RateLimitRule(key=f"otp:{user_id}", limit=5, window_seconds=300)
)
```
