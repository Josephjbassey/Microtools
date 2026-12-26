# microtools-orgs

Multi-tenant organizations, memberships, invitations, and fail-closed tenant query guard.

## Installation & Setup
```bash
pip install microtools-orgs
```
```python
INSTALLED_APPS = [..., "microtools_orgs.django_app"]
```

## Use Cases & Functions

### `CreateOrgUseCase(repo, event_bus=None)`
Creates an `Organization`, adds the creator as `"owner"`, and emits `orgs.created`.

### `InviteMemberUseCase(repo, event_bus=None)` & `AcceptInvitationUseCase(repo, event_bus=None)`
Creates invitations (`orgs.invite_created`) and atomically converts accepted invites into `Membership` rows (`orgs.member_added`), rejecting duplicate accepts.

### Fail-Closed Tenant Guard (`use_tenant`, `TenantScopedManager`)
Attach `objects = TenantScopedManager()` to any model with an `org_id` field. Queries outside `with use_tenant(org_id):` raise `TenantContextError` automatically—preventing accidental cross-tenant leaks.
