from django.db import models


class AuditLog(models.Model):
    entry_id = models.CharField(max_length=64, unique=True)
    action = models.CharField(max_length=255, db_index=True)
    actor_id = models.CharField(max_length=128, null=True, blank=True, db_index=True)
    subject_id = models.CharField(max_length=128, null=True, blank=True, db_index=True)
    metadata = models.JSONField(default=dict, blank=True)
    occurred_at = models.DateTimeField(db_index=True)

    class Meta:
        ordering = ("-occurred_at",)

    def __str__(self) -> str:
        return f"{self.action} ({self.entry_id})"