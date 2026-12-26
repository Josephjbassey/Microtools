# microtools-ratelimit

Contextual rate limiting and free-tier abuse guard backed by Django cache (LocMem or Redis).

Part of the **Microtools** Clean Architecture Django plugin suite.

## Install
```bash
pip install microtools-ratelimit
```

## Quick Setup
```python
INSTALLED_APPS += ["microtools_ratelimit.django_app"]
```
