from django.db import models


class WebhookEndpointModel(models.Model):
    endpoint_id = models.CharField(max_length=64, unique=True)
    url = models.URLField(max_length=500)
    secret = models.CharField(max_length=255)
    event_patterns = models.JSONField(default=list, blank=True)
    is_active = models.BooleanField(default=True, db_index=True)

    def __str__(self) -> str:
        return self.url


class WebhookDeliveryModel(models.Model):
    delivery_id = models.CharField(max_length=64, unique=True)
    endpoint_id = models.CharField(max_length=64, db_index=True)
    event_id = models.CharField(max_length=64, db_index=True)
    event_name = models.CharField(max_length=255)
    status = models.CharField(max_length=32, db_index=True)
    response_code = models.IntegerField(null=True, blank=True)
    delivered_at = models.DateTimeField(db_index=True)

    class Meta:
        ordering = ("-delivered_at",)

    def __str__(self) -> str:
        return f"{self.event_name} -> {self.status}"


class InboundWebhookEventModel(models.Model):
    provider = models.CharField(max_length=64)
    external_event_id = models.CharField(max_length=128)
    event_type = models.CharField(max_length=128)
    payload = models.JSONField(default=dict, blank=True)
    received_at = models.DateTimeField(db_index=True)

    class Meta:
        unique_together = (("provider", "external_event_id"),)

    def __str__(self) -> str:
        return f"{self.provider}:{self.external_event_id}"
