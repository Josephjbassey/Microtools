# microtools-audit

Immutable audit trail & activity log plugin for Django. Subscribes to `microtools-core` domain events automatically and exposes `RecordAuditUseCase` / `ListRecentAuditsUseCase`.

Part of the **Microtools** Clean Architecture Django plugin suite.

## Install
```bash
pip install microtools-audit
```

## Quick Setup
```python
INSTALLED_APPS += ["microtools_audit.django_app"]
```
