import pytest
from django.core.cache import cache
from microtools_ratelimit.adapters.django_cache import DjangoCacheRateLimiter
from microtools_ratelimit.application.use_cases import (
    CheckRateLimitUseCase,
    RateLimitExceededError,
)
from microtools_ratelimit.domain.entities import RateLimitRule


@pytest.mark.django_db
def test_django_cache_rate_limiter() -> None:
    cache.clear()
    uc = CheckRateLimitUseCase(limiter=DjangoCacheRateLimiter())
    rule = RateLimitRule(key="api:org-99", limit=2, window_seconds=60)

    assert uc.execute(rule).allowed is True
    assert uc.execute(rule).allowed is True
    with pytest.raises(RateLimitExceededError):
        uc.execute(rule)
