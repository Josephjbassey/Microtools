from django.contrib import admin

from microtools_billing.django_app.models import PlanModel, SubscriptionModel


@admin.register(PlanModel)
class PlanAdmin(admin.ModelAdmin):
    list_display = ("plan_id", "name", "price_cents", "currency")


@admin.register(SubscriptionModel)
class SubscriptionAdmin(admin.ModelAdmin):
    list_display = ("customer_id", "plan_id", "status", "started_at")
