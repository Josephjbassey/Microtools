from django.db import models


class NotificationLog(models.Model):
    notification_id = models.CharField(max_length=64, unique=True)
    recipient = models.CharField(max_length=255, db_index=True)
    channel = models.CharField(max_length=32, db_index=True)
    subject = models.CharField(max_length=255, blank=True)
    body = models.TextField()
    status = models.CharField(max_length=32, db_index=True)
    metadata = models.JSONField(default=dict, blank=True)
    created_at = models.DateTimeField(db_index=True)

    class Meta:
        ordering = ("-created_at",)

    def __str__(self) -> str:
        return f"[{self.channel}:{self.status}] {self.recipient}"
