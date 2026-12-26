from collections.abc import Iterator
from contextlib import contextmanager
from contextvars import ContextVar

from django.db import models

_current_org_id: ContextVar[str | None] = ContextVar("microtools_current_org_id", default=None)


class TenantContextError(RuntimeError):
    """Raised when querying a tenant-scoped model without an active org context."""


def get_current_org_id() -> str | None:
    return _current_org_id.get()


@contextmanager
def use_tenant(org_id: str) -> Iterator[str]:
    if not org_id.strip():
        raise ValueError("org_id cannot be empty.")
    token = _current_org_id.set(org_id)
    try:
        yield org_id
    finally:
        _current_org_id.reset(token)


class TenantScopedManager(models.Manager):  # type: ignore[type-arg]
    """Fail-closed Django Manager that enforces org_id filtering on every query."""

    def get_queryset(self) -> models.QuerySet:  # type: ignore[type-arg]
        org_id = get_current_org_id()
        if org_id is None:
            raise TenantContextError(
                "No active tenant context. Wrap query in 'with use_tenant(org_id):'."
            )
        return super().get_queryset().filter(org_id=org_id)
