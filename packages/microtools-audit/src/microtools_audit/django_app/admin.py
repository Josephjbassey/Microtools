from django.contrib import admin
from django.http import HttpRequest

from microtools_audit.django_app.models import AuditLog


@admin.register(AuditLog)
class AuditLogAdmin(admin.ModelAdmin):
    list_display = ("action", "actor_id", "subject_id", "occurred_at")
    list_filter = ("action",)
    search_fields = ("entry_id", "action", "actor_id", "subject_id")
    readonly_fields = (
        "entry_id",
        "action",
        "actor_id",
        "subject_id",
        "metadata",
        "occurred_at",
    )

    def has_add_permission(self, request: HttpRequest) -> bool:
        return False

    def has_change_permission(
        self, request: HttpRequest, obj: AuditLog | None = None
    ) -> bool:
        return False

    def has_delete_permission(
        self, request: HttpRequest, obj: AuditLog | None = None
    ) -> bool:
        return False