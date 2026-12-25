from django.db import models


class StoredFileModel(models.Model):
    file_id = models.CharField(max_length=64, unique=True)
    owner_id = models.CharField(max_length=128, db_index=True)
    filename = models.CharField(max_length=255)
    content_type = models.CharField(max_length=128)
    size_bytes = models.BigIntegerField()
    storage_key = models.CharField(max_length=512, unique=True)
    created_at = models.DateTimeField(db_index=True)

    class Meta:
        ordering = ("-created_at",)

    def __str__(self) -> str:
        return f"{self.filename} ({self.size_bytes} bytes)"
