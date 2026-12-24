import pytest
from django.test import Client
from microtools_audit.django_app.models import AuditLog
from microtools_auth.adapters.django_repo import (
    DjangoApiKeyRepository,
    DjangoMagicLinkRepository,
)
from microtools_auth.application.use_cases import (
    CreateApiKeyCommand,
    CreateApiKeyUseCase,
    CreateMagicLinkCommand,
    CreateMagicLinkUseCase,
    VerifyApiKeyUseCase,
    VerifyMagicLinkUseCase,
)
from microtools_core.runtime import get_event_bus


@pytest.mark.django_db
def test_magic_link_flow_with_django_repo_and_audit_coupling() -> None:
    repo = DjangoMagicLinkRepository()
    bus = get_event_bus()

    _, raw_token = CreateMagicLinkUseCase(repo=repo, event_bus=bus).execute(
        CreateMagicLinkCommand(email="magic@example.com")
    )
    verified = VerifyMagicLinkUseCase(repo=repo, event_bus=bus).execute(raw_token)

    assert verified.email == "magic@example.com"
    assert verified.is_used()
    actions = list(AuditLog.objects.values_list("action", flat=True))
    assert "auth.magic_link_requested" in actions
    assert "auth.login_succeeded" in actions


@pytest.mark.django_db
def test_api_key_flow_with_django_repo() -> None:
    repo = DjangoApiKeyRepository()
    created, raw_key = CreateApiKeyUseCase(repo=repo).execute(
        CreateApiKeyCommand(owner_id="u-99", name="Prod Key")
    )
    verified = VerifyApiKeyUseCase(repo=repo).execute(raw_key)
    assert verified.key_id == created.key_id


@pytest.mark.django_db
def test_magic_link_request_endpoint(client: Client) -> None:
    response = client.post(
        "/auth/magic-link/request/",
        data={"email": "api@example.com"},
        content_type="application/json",
    )
    assert response.status_code == 201
    assert response.json()["email"] == "api@example.com"
