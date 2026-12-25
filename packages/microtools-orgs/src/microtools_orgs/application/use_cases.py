from dataclasses import dataclass
from datetime import UTC, datetime
from uuid import uuid4

from microtools_core.domain.events import DomainEvent
from microtools_core.ports.event_bus import EventBusPort

from microtools_orgs.application.ports import OrgRepositoryPort
from microtools_orgs.domain.entities import Invitation, Membership, Organization


@dataclass(frozen=True)
class CreateOrgCommand:
    name: str
    slug: str
    owner_id: str


class CreateOrgUseCase:
    def __init__(
        self,
        repo: OrgRepositoryPort,
        event_bus: EventBusPort | None = None,
    ) -> None:
        self._repo = repo
        self._event_bus = event_bus

    def execute(self, cmd: CreateOrgCommand) -> Organization:
        now = datetime.now(UTC)
        org = self._repo.save_org(
            Organization(
                org_id=str(uuid4()),
                name=cmd.name.strip(),
                slug=cmd.slug.strip().lower(),
                owner_id=cmd.owner_id,
                created_at=now,
            )
        )
        self._repo.add_membership(
            Membership(
                org_id=org.org_id,
                member_id=cmd.owner_id,
                role="owner",
                joined_at=now,
            )
        )
        if self._event_bus is not None:
            self._event_bus.publish(
                DomainEvent(
                    name="orgs.created",
                    payload={"org_id": org.org_id, "owner_id": org.owner_id},
                    source_plugin="orgs",
                )
            )
        return org


@dataclass(frozen=True)
class InviteMemberCommand:
    org_id: str
    email: str
    role: str = "member"


class InviteMemberUseCase:
    def __init__(
        self,
        repo: OrgRepositoryPort,
        event_bus: EventBusPort | None = None,
    ) -> None:
        self._repo = repo
        self._event_bus = event_bus

    def execute(self, cmd: InviteMemberCommand) -> Invitation:
        if self._repo.get_org(cmd.org_id) is None:
            raise ValueError(f"Organization '{cmd.org_id}' not found.")
        invite = self._repo.save_invitation(
            Invitation(
                invite_id=str(uuid4()),
                org_id=cmd.org_id,
                email=cmd.email.strip(),
                role=cmd.role,
                created_at=datetime.now(UTC),
            )
        )
        if self._event_bus is not None:
            self._event_bus.publish(
                DomainEvent(
                    name="orgs.invite_created",
                    payload={
                        "invite_id": invite.invite_id,
                        "org_id": invite.org_id,
                        "email": invite.email,
                    },
                    source_plugin="orgs",
                )
            )
        return invite


class AcceptInvitationUseCase:
    def __init__(
        self,
        repo: OrgRepositoryPort,
        event_bus: EventBusPort | None = None,
    ) -> None:
        self._repo = repo
        self._event_bus = event_bus

    def execute(self, invite_id: str, member_id: str) -> Membership:
        invite = self._repo.get_invitation(invite_id)
        if invite is None:
            raise ValueError(f"Invitation '{invite_id}' not found.")
        if invite.accepted_at is not None:
            raise ValueError("Invitation has already been accepted.")
        now = datetime.now(UTC)
        self._repo.mark_invitation_accepted(invite_id, now)
        membership = self._repo.add_membership(
            Membership(
                org_id=invite.org_id,
                member_id=member_id,
                role=invite.role,
                joined_at=now,
            )
        )
        if self._event_bus is not None:
            self._event_bus.publish(
                DomainEvent(
                    name="orgs.member_added",
                    payload={
                        "org_id": membership.org_id,
                        "member_id": membership.member_id,
                        "role": membership.role,
                    },
                    source_plugin="orgs",
                )
            )
        return membership
