from django.contrib import admin

from microtools_orgs.django_app.models import (
    InvitationModel,
    MembershipModel,
    OrganizationModel,
)


@admin.register(OrganizationModel)
class OrganizationAdmin(admin.ModelAdmin):
    list_display = ("name", "slug", "owner_id", "created_at")


@admin.register(MembershipModel)
class MembershipAdmin(admin.ModelAdmin):
    list_display = ("org_id", "member_id", "role", "joined_at")


@admin.register(InvitationModel)
class InvitationAdmin(admin.ModelAdmin):
    list_display = ("org_id", "email", "role", "accepted_at")
