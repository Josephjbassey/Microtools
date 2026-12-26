# microtools-audit

Immutable, append-only audit trail plugin for Django. Works standalone or automatically records every `DomainEvent` emitted across coupled Microtools plugins.

## Installation & Setup
```bash
pip install microtools-audit
```
```python
# settings.py
INSTALLED_APPS = [..., "microtools_audit.django_app"]

# urls.py (staff-only endpoint)
urlpatterns = [..., path("audit/", include("microtools_audit.django_app.urls"))]
```
Run `python manage.py migrate`.

## Use Cases & Functions

### `RecordAuditUseCase(repo: AuditRepositoryPort)`
Records an immutable `AuditEntry` (`entry_id`, `action`, `actor_id`, `subject_id`, `metadata`, `occurred_at`).
```python
from microtools_audit.adapters.django_repo import DjangoAuditRepository
from microtools_audit.application.use_cases import RecordAuditCommand, RecordAuditUseCase

entry = RecordAuditUseCase(repo=DjangoAuditRepository()).execute(
    RecordAuditCommand(
        action="invoice.paid",
        actor_id="user-1",
        subject_id="inv-99",
        metadata={"amount": 2900},
    )
)
```

### `ListRecentAuditsUseCase(repo: AuditRepositoryPort)`
Returns the most recent audit entries (newest first). Raises `ValueError` if `limit <= 0`.
```python
entries = ListRecentAuditsUseCase(repo=DjangoAuditRepository()).execute(limit=25)
```

## Event Coupling
- **Subscribes to**: `"*"` (all `DomainEvent`s on `get_event_bus()`).

## Security
- `GET /audit/recent/` requires an authenticated **staff** user (`401` if anonymous, `403` if non-staff).
- `AuditLog` is read-only in Django Admin.
