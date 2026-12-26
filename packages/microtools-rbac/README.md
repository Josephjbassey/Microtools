# microtools-rbac

Scoped Role-Based Access Control (RBAC) plugin for Django.

## Installation & Setup
```bash
pip install microtools-rbac
```
```python
INSTALLED_APPS = [..., "microtools_rbac.django_app"]
urlpatterns = [..., path("rbac/", include("microtools_rbac.django_app.urls"))]
```

## Use Cases & Functions

### `ensure_role(repo, name, permissions)`
Idempotently creates a role with a `frozenset[str]` of permissions (supports `"*"` wildcard).

### `AssignRoleUseCase(repo, event_bus=None)`
Assigns a role to a `subject_id` within a `scope` (e.g., `"*"` or `"org:123"`) and emits `rbac.role_assigned`.
```python
AssignRoleUseCase(DjangoRbacRepository(), get_event_bus()).execute(
    AssignRoleCommand(subject_id="u-1", role_name="editor", scope="org-1")
)
```

### `CheckPermissionUseCase(repo)`
Evaluates whether `subject_id` holds `permission` in `scope` (matching exact scope or `"*"` global scope).
```python
allowed = CheckPermissionUseCase(DjangoRbacRepository()).execute("u-1", "invoices:write", scope="org-1")
```

## Event Coupling
- Automatically subscribes to `"auth.user_registered"` to assign the default `"member"` role.

## Security
- `GET /rbac/check/` requires login (`401`) and restricts non-staff users to checking their own `subject_id` (`403`).
