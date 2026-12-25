from django.contrib import admin

from microtools_rbac.django_app.models import RoleAssignmentModel, RoleModel


@admin.register(RoleModel)
class RoleAdmin(admin.ModelAdmin):
    list_display = ("name",)
    search_fields = ("name",)


@admin.register(RoleAssignmentModel)
class RoleAssignmentAdmin(admin.ModelAdmin):
    list_display = ("subject_id", "role_name", "scope")
    search_fields = ("subject_id", "role_name", "scope")
