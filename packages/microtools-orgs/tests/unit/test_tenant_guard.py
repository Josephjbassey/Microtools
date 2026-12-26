import pytest
from microtools_orgs.adapters.tenant_guard import (
    TenantContextError,
    TenantScopedManager,
    get_current_org_id,
    use_tenant,
)


def test_use_tenant_context_and_fail_closed_guard() -> None:
    assert get_current_org_id() is None
    manager = TenantScopedManager()

    with pytest.raises(TenantContextError):
        manager.get_queryset()

    with use_tenant("org-42") as active:
        assert active == "org-42"
        assert get_current_org_id() == "org-42"

    assert get_current_org_id() is None
