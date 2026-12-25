import pytest
from microtools_billing.application.use_cases import (
    CancelSubscriptionUseCase,
    SubscribeCommand,
    SubscribeUseCase,
)
from microtools_billing.domain.entities import Plan, Subscription, SubscriptionStatus
from microtools_core.adapters.in_memory_event_bus import InMemoryEventBus
from microtools_core.domain.events import DomainEvent


class FakePaymentGateway:
    def __init__(self) -> None:
        self.charges: list[tuple[str, int, str]] = []

    def charge(self, customer_id: str, amount_cents: int, currency: str) -> str:
        self.charges.append((customer_id, amount_cents, currency))
        return "tx_fake_123"


class InMemoryBillingRepo:
    def __init__(self) -> None:
        self._plans: dict[str, Plan] = {}
        self._subs: dict[str, Subscription] = {}

    def save_plan(self, plan: Plan) -> Plan:
        self._plans[plan.plan_id] = plan
        return plan

    def get_plan(self, plan_id: str) -> Plan | None:
        return self._plans.get(plan_id)

    def save_subscription(self, sub: Subscription) -> Subscription:
        self._subs[sub.subscription_id] = sub
        return sub

    def get_subscription(self, subscription_id: str) -> Subscription | None:
        return self._subs.get(subscription_id)


def test_subscribe_and_cancel_emits_events() -> None:
    repo = InMemoryBillingRepo()
    repo.save_plan(Plan(plan_id="pro", name="Pro", price_cents=2900))
    gateway = FakePaymentGateway()
    bus = InMemoryEventBus()
    events: list[DomainEvent] = []
    bus.subscribe("*", events.append)

    sub = SubscribeUseCase(repo=repo, gateway=gateway, event_bus=bus).execute(
        SubscribeCommand(customer_id="c-1", plan_id="pro")
    )
    assert sub.status == SubscriptionStatus.ACTIVE
    assert gateway.charges == [("c-1", 2900, "USD")]

    canceled = CancelSubscriptionUseCase(repo=repo, event_bus=bus).execute(
        sub.subscription_id
    )
    assert canceled.status == SubscriptionStatus.CANCELED
    assert [e.name for e in events] == [
        "billing.subscription_created",
        "billing.subscription_canceled",
    ]


def test_subscribe_missing_plan_raises() -> None:
    with pytest.raises(ValueError, match="does not exist"):
        SubscribeUseCase(
            repo=InMemoryBillingRepo(),
            gateway=FakePaymentGateway(),
        ).execute(SubscribeCommand(customer_id="c-1", plan_id="missing"))
