from datetime import datetime

import pytest
from microtools_core.adapters.in_memory_event_bus import InMemoryEventBus
from microtools_core.domain.events import DomainEvent
from microtools_orgs.application.use_cases import (
    AcceptInvitationUseCase,
    CreateOrgCommand,
    CreateOrgUseCase,
    InviteMemberCommand,
    InviteMemberUseCase,
)
from microtools_orgs.domain.entities import Invitation, Membership, Organization


class InMemoryOrgRepo:
    def __init__(self) -> None:
        self._orgs: dict[str, Organization] = {}
        self._memberships: list[Membership] = []
        self._invites: dict[str, Invitation] = {}

    def save_org(self, org: Organization) -> Organization:
        self._orgs[org.org_id] = org
        return org

    def get_org(self, org_id: str) -> Organization | None:
        return self._orgs.get(org_id)

    def add_membership(self, membership: Membership) -> Membership:
        self._memberships.append(membership)
        return membership

    def list_memberships(self, org_id: str) -> list[Membership]:
        return [m for m in self._memberships if m.org_id == org_id]

    def save_invitation(self, invite: Invitation) -> Invitation:
        self._invites[invite.invite_id] = invite
        return invite

    def get_invitation(self, invite_id: str) -> Invitation | None:
        return self._invites.get(invite_id)

    def mark_invitation_accepted(self, invite_id: str, accepted_at: datetime) -> None:
        inv = self._invites[invite_id]
        self._invites[invite_id] = Invitation(
            invite_id=inv.invite_id,
            org_id=inv.org_id,
            email=inv.email,
            role=inv.role,
            created_at=inv.created_at,
            accepted_at=accepted_at,
        )


def test_create_org_invite_and_accept_emits_events() -> None:
    repo = InMemoryOrgRepo()
    bus = InMemoryEventBus()
    events: list[DomainEvent] = []
    bus.subscribe("*", events.append)

    org = CreateOrgUseCase(repo=repo, event_bus=bus).execute(
        CreateOrgCommand(name="Acme", slug="acme", owner_id="u-1")
    )
    invite = InviteMemberUseCase(repo=repo, event_bus=bus).execute(
        InviteMemberCommand(org_id=org.org_id, email="dev@acme.com", role="editor")
    )
    membership = AcceptInvitationUseCase(repo=repo, event_bus=bus).execute(
        invite.invite_id, member_id="u-2"
    )

    assert membership.role == "editor"
    assert len(repo.list_memberships(org.org_id)) == 2
    assert [e.name for e in events] == [
        "orgs.created",
        "orgs.invite_created",
        "orgs.member_added",
    ]


def test_accept_twice_raises() -> None:
    repo = InMemoryOrgRepo()
    org = CreateOrgUseCase(repo=repo).execute(
        CreateOrgCommand(name="Acme", slug="acme", owner_id="u-1")
    )
    invite = InviteMemberUseCase(repo=repo).execute(
        InviteMemberCommand(org_id=org.org_id, email="dev@acme.com")
    )
    AcceptInvitationUseCase(repo=repo).execute(invite.invite_id, member_id="u-2")
    with pytest.raises(ValueError, match="already been accepted"):
        AcceptInvitationUseCase(repo=repo).execute(invite.invite_id, member_id="u-3")
