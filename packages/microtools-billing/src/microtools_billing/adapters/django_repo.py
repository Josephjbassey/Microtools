from microtools_billing.django_app.models import PlanModel, SubscriptionModel
from microtools_billing.domain.entities import Plan, Subscription, SubscriptionStatus


class DjangoBillingRepository:
    def save_plan(self, plan: Plan) -> Plan:
        row, _ = PlanModel.objects.update_or_create(
            plan_id=plan.plan_id,
            defaults={"name": plan.name, "price_cents": plan.price_cents, "currency": plan.currency},
        )
        return Plan(
            plan_id=row.plan_id,
            name=row.name,
            price_cents=row.price_cents,
            currency=row.currency,
        )

    def get_plan(self, plan_id: str) -> Plan | None:
        row = PlanModel.objects.filter(plan_id=plan_id).first()
        if row is None:
            return None
        return Plan(
            plan_id=row.plan_id,
            name=row.name,
            price_cents=row.price_cents,
            currency=row.currency,
        )

    def save_subscription(self, sub: Subscription) -> Subscription:
        row, _ = SubscriptionModel.objects.update_or_create(
            subscription_id=sub.subscription_id,
            defaults={
                "customer_id": sub.customer_id,
                "plan_id": sub.plan_id,
                "status": str(sub.status),
                "started_at": sub.started_at,
                "canceled_at": sub.canceled_at,
            },
        )
        return Subscription(
            subscription_id=row.subscription_id,
            customer_id=row.customer_id,
            plan_id=row.plan_id,
            status=SubscriptionStatus(row.status),
            started_at=row.started_at,
            canceled_at=row.canceled_at,
        )

    def get_subscription(self, subscription_id: str) -> Subscription | None:
        row = SubscriptionModel.objects.filter(subscription_id=subscription_id).first()
        if row is None:
            return None
        return Subscription(
            subscription_id=row.subscription_id,
            customer_id=row.customer_id,
            plan_id=row.plan_id,
            status=SubscriptionStatus(row.status),
            started_at=row.started_at,
            canceled_at=row.canceled_at,
        )
