from django.db import models


class PlanModel(models.Model):
    plan_id = models.CharField(max_length=64, unique=True)
    name = models.CharField(max_length=128)
    price_cents = models.IntegerField()
    currency = models.CharField(max_length=8, default="USD")

    def __str__(self) -> str:
        return f"{self.name} ({self.price_cents} {self.currency})"


class SubscriptionModel(models.Model):
    subscription_id = models.CharField(max_length=64, unique=True)
    customer_id = models.CharField(max_length=128, db_index=True)
    plan_id = models.CharField(max_length=64, db_index=True)
    status = models.CharField(max_length=32, db_index=True)
    started_at = models.DateTimeField()
    canceled_at = models.DateTimeField(null=True, blank=True)

    def __str__(self) -> str:
        return f"{self.customer_id} -> {self.plan_id} ({self.status})"


class CreditTransactionModel(models.Model):
    tx_id = models.CharField(max_length=64, unique=True)
    account_id = models.CharField(max_length=128, db_index=True)
    delta = models.IntegerField()
    reason = models.CharField(max_length=128, default="usage")
    created_at = models.DateTimeField(db_index=True)

    class Meta:
        ordering = ("-created_at",)

    def __str__(self) -> str:
        return f"{self.account_id}: {self.delta:+d} ({self.reason})"
