from datetime import datetime

from microtools_orgs.django_app.models import (
    InvitationModel,
    MembershipModel,
    OrganizationModel,
)
from microtools_orgs.domain.entities import Invitation, Membership, Organization


class DjangoOrgRepository:
    def save_org(self, org: Organization) -> Organization:
        row = OrganizationModel.objects.create(
            org_id=org.org_id,
            name=org.name,
            slug=org.slug,
            owner_id=org.owner_id,
            created_at=org.created_at,
        )
        return Organization(
            org_id=row.org_id,
            name=row.name,
            slug=row.slug,
            owner_id=row.owner_id,
            created_at=row.created_at,
        )

    def get_org(self, org_id: str) -> Organization | None:
        row = OrganizationModel.objects.filter(org_id=org_id).first()
        if row is None:
            return None
        return Organization(
            org_id=row.org_id,
            name=row.name,
            slug=row.slug,
            owner_id=row.owner_id,
            created_at=row.created_at,
        )

    def add_membership(self, membership: Membership) -> Membership:
        row, _ = MembershipModel.objects.get_or_create(
            org_id=membership.org_id,
            member_id=membership.member_id,
            defaults={"role": membership.role, "joined_at": membership.joined_at},
        )
        return Membership(
            org_id=row.org_id,
            member_id=row.member_id,
            role=row.role,
            joined_at=row.joined_at,
        )

    def list_memberships(self, org_id: str) -> list[Membership]:
        return [
            Membership(
                org_id=r.org_id,
                member_id=r.member_id,
                role=r.role,
                joined_at=r.joined_at,
            )
            for r in MembershipModel.objects.filter(org_id=org_id)
        ]

    def save_invitation(self, invite: Invitation) -> Invitation:
        row = InvitationModel.objects.create(
            invite_id=invite.invite_id,
            org_id=invite.org_id,
            email=invite.email,
            role=invite.role,
            created_at=invite.created_at,
            accepted_at=invite.accepted_at,
        )
        return Invitation(
            invite_id=row.invite_id,
            org_id=row.org_id,
            email=row.email,
            role=row.role,
            created_at=row.created_at,
            accepted_at=row.accepted_at,
        )

    def get_invitation(self, invite_id: str) -> Invitation | None:
        row = InvitationModel.objects.filter(invite_id=invite_id).first()
        if row is None:
            return None
        return Invitation(
            invite_id=row.invite_id,
            org_id=row.org_id,
            email=row.email,
            role=row.role,
            created_at=row.created_at,
            accepted_at=row.accepted_at,
        )

    def mark_invitation_accepted(self, invite_id: str, accepted_at: datetime) -> None:
        InvitationModel.objects.filter(invite_id=invite_id).update(accepted_at=accepted_at)
