from django.contrib import admin

from microtools_files.django_app.models import StoredFileModel


@admin.register(StoredFileModel)
class StoredFileAdmin(admin.ModelAdmin):
    list_display = ("filename", "owner_id", "size_bytes", "created_at")
    search_fields = ("filename", "owner_id", "file_id")
