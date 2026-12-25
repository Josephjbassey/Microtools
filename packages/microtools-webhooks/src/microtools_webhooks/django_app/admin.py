from django.contrib import admin

from microtools_webhooks.django_app.models import (
    WebhookDeliveryModel,
    WebhookEndpointModel,
)


@admin.register(WebhookEndpointModel)
class WebhookEndpointAdmin(admin.ModelAdmin):
    list_display = ("url", "is_active")


@admin.register(WebhookDeliveryModel)
class WebhookDeliveryAdmin(admin.ModelAdmin):
    list_display = ("delivered_at", "event_name", "status", "response_code")
