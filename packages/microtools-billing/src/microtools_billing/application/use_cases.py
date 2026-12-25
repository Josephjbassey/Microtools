from dataclasses import dataclass
from datetime import UTC, datetime
from uuid import uuid4

from microtools_core.domain.events import DomainEvent
from microtools_core.ports.event_bus import EventBusPort

from microtools_billing.application.ports import (
    BillingRepositoryPort,
    PaymentGatewayPort,
)
from microtools_billing.domain.entities import Subscription, SubscriptionStatus


@dataclass(frozen=True)
class SubscribeCommand:
    customer_id: str
    plan_id: str


class SubscribeUseCase:
    def __init__(
        self,
        repo: BillingRepositoryPort,
        gateway: PaymentGatewayPort,
        event_bus: EventBusPort | None = None,
    ) -> None:
        self._repo = repo
        self._gateway = gateway
        self._event_bus = event_bus

    def execute(self, cmd: SubscribeCommand) -> Subscription:
        plan = self._repo.get_plan(cmd.plan_id)
        if plan is None:
            raise ValueError(f"Plan '{cmd.plan_id}' does not exist.")
        if plan.price_cents > 0:
            self._gateway.charge(cmd.customer_id, plan.price_cents, plan.currency)
        sub = self._repo.save_subscription(
            Subscription(
                subscription_id=str(uuid4()),
                customer_id=cmd.customer_id,
                plan_id=plan.plan_id,
                status=SubscriptionStatus.ACTIVE,
                started_at=datetime.now(UTC),
            )
        )
        if self._event_bus is not None:
            self._event_bus.publish(
                DomainEvent(
                    name="billing.subscription_created",
                    payload={
                        "subscription_id": sub.subscription_id,
                        "customer_id": sub.customer_id,
                        "plan_id": sub.plan_id,
                    },
                    source_plugin="billing",
                )
            )
        return sub


class CancelSubscriptionUseCase:
    def __init__(
        self,
        repo: BillingRepositoryPort,
        event_bus: EventBusPort | None = None,
    ) -> None:
        self._repo = repo
        self._event_bus = event_bus

    def execute(self, subscription_id: str) -> Subscription:
        sub = self._repo.get_subscription(subscription_id)
        if sub is None:
            raise ValueError(f"Subscription '{subscription_id}' not found.")
        canceled = self._repo.save_subscription(
            Subscription(
                subscription_id=sub.subscription_id,
                customer_id=sub.customer_id,
                plan_id=sub.plan_id,
                status=SubscriptionStatus.CANCELED,
                started_at=sub.started_at,
                canceled_at=datetime.now(UTC),
            )
        )
        if self._event_bus is not None:
            self._event_bus.publish(
                DomainEvent(
                    name="billing.subscription_canceled",
                    payload={"subscription_id": canceled.subscription_id},
                    source_plugin="billing",
                )
            )
        return canceled
