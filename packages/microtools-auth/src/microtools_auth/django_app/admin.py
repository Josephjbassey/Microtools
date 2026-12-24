from django.contrib import admin

from microtools_auth.django_app.models import ApiKeyModel, MagicLinkTokenModel


@admin.register(MagicLinkTokenModel)
class MagicLinkTokenAdmin(admin.ModelAdmin):
    list_display = ("email", "expires_at", "used_at")
    search_fields = ("email", "token_id")


@admin.register(ApiKeyModel)
class ApiKeyAdmin(admin.ModelAdmin):
    list_display = ("key_prefix", "name", "owner_id", "created_at", "revoked_at")
    search_fields = ("owner_id", "name", "key_prefix")
