import pytest
from django.test import Client
from microtools_core.domain.events import DomainEvent
from microtools_core.runtime import get_event_bus
from microtools_rbac.adapters.django_repo import DjangoRbacRepository
from microtools_rbac.application.use_cases import (
    AssignRoleCommand,
    AssignRoleUseCase,
    CheckPermissionUseCase,
    ensure_role,
)


@pytest.mark.django_db
def test_rbac_django_repo_and_permission_check() -> None:
    repo = DjangoRbacRepository()
    ensure_role(repo, "admin", frozenset({"*"}))
    AssignRoleUseCase(repo=repo, event_bus=get_event_bus()).execute(
        AssignRoleCommand(subject_id="u-1", role_name="admin")
    )

    assert CheckPermissionUseCase(repo=repo).execute("u-1", "anything:here") is True


@pytest.mark.django_db
def test_auth_user_registered_assigns_default_member_role() -> None:
    repo = DjangoRbacRepository()
    ensure_role(repo, "member", frozenset({"profile:read"}))

    get_event_bus().publish(
        DomainEvent(
            name="auth.user_registered",
            payload={"email": "new@example.com", "actor_id": "u-new"},
            source_plugin="auth",
        )
    )

    assert (
        CheckPermissionUseCase(repo=repo).execute("u-new", "profile:read") is True
    )


@pytest.mark.django_db
def test_check_permission_endpoint(client: Client) -> None:
    from django.contrib.auth.models import User

    user = User.objects.create_user(username="u2", password="pw")
    other = User.objects.create_user(username="other", password="pw")

    repo = DjangoRbacRepository()
    ensure_role(repo, "viewer", frozenset({"docs:read"}))
    AssignRoleUseCase(repo=repo).execute(
        AssignRoleCommand(subject_id=str(user.pk), role_name="viewer")
    )

    assert client.get(f"/rbac/check/?subject_id={user.pk}&permission=docs:read").status_code == 401

    client.force_login(other)
    assert client.get(f"/rbac/check/?subject_id={user.pk}&permission=docs:read").status_code == 403

    client.force_login(user)
    resp = client.get(f"/rbac/check/?subject_id={user.pk}&permission=docs:read")
    assert resp.status_code == 200
    assert resp.json()["allowed"] is True
