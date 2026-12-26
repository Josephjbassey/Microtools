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
from django.db import transaction
from django.db.models import Sum

from microtools_billing.django_app.models import CreditTransactionModel
from microtools_billing.domain.entities import CreditTransaction


class DjangoCreditLedger:
    def record(self, tx: CreditTransaction) -> CreditTransaction:
        row = CreditTransactionModel.objects.create(
            tx_id=tx.tx_id,
            account_id=tx.account_id,
            delta=tx.delta,
            reason=tx.reason,
            created_at=tx.created_at,
        )
        return CreditTransaction(
            tx_id=row.tx_id,
            account_id=row.account_id,
            delta=row.delta,
            reason=row.reason,
            created_at=row.created_at,
        )

    def get_balance(self, account_id: str) -> int:
        agg = CreditTransactionModel.objects.filter(account_id=account_id).aggregate(
            total=Sum("delta")
        )
        return int(agg["total"] or 0)

    def consume_atomic(self, tx: CreditTransaction) -> int:
        with transaction.atomic():
            rows = CreditTransactionModel.objects.select_for_update().filter(
                account_id=tx.account_id
            )
            current = int(rows.aggregate(total=Sum("delta"))["total"] or 0)
            needed = -tx.delta
            if current < needed:
                raise ValueError(f"Insufficient credits: have {current}, need {needed}.")
            CreditTransactionModel.objects.create(
                tx_id=tx.tx_id,
                account_id=tx.account_id,
                delta=tx.delta,
                reason=tx.reason,
                created_at=tx.created_at,
            )
            return current + tx.delta
