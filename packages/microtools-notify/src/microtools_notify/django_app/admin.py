from django.contrib import admin

from microtools_notify.django_app.models import NotificationLog


@admin.register(NotificationLog)
class NotificationLogAdmin(admin.ModelAdmin):
    list_display = ("created_at", "channel", "status", "recipient", "subject")
    list_filter = ("channel", "status")
    search_fields = ("recipient", "subject", "notification_id")
    readonly_fields = (
        "notification_id",
        "recipient",
        "channel",
        "subject",
        "body",
        "status",
        "metadata",
        "created_at",
    )

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False
