import pytest
from microtools_audit.django_app.models import AuditLog
from microtools_core.runtime import get_event_bus
from microtools_orgs.adapters.django_repo import DjangoOrgRepository
from microtools_orgs.application.use_cases import (
    AcceptInvitationUseCase,
    CreateOrgCommand,
    CreateOrgUseCase,
    InviteMemberCommand,
    InviteMemberUseCase,
)


@pytest.mark.django_db
def test_orgs_django_repo_and_audit_coupling() -> None:
    repo = DjangoOrgRepository()
    bus = get_event_bus()

    org = CreateOrgUseCase(repo=repo, event_bus=bus).execute(
        CreateOrgCommand(name="Beta", slug="beta", owner_id="u-10")
    )
    invite = InviteMemberUseCase(repo=repo, event_bus=bus).execute(
        InviteMemberCommand(org_id=org.org_id, email="dev@beta.io")
    )
    AcceptInvitationUseCase(repo=repo, event_bus=bus).execute(
        invite.invite_id, member_id="u-11"
    )

    assert len(repo.list_memberships(org.org_id)) == 2
    actions = list(AuditLog.objects.values_list("action", flat=True))
    assert "orgs.created" in actions
    assert "orgs.invite_created" in actions
    assert "orgs.member_added" in actions
