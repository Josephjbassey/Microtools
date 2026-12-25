import pytest
from microtools_audit.django_app.models import AuditLog
from microtools_billing.adapters.django_repo import DjangoBillingRepository
from microtools_billing.application.use_cases import (
    CancelSubscriptionUseCase,
    SubscribeCommand,
    SubscribeUseCase,
)
from microtools_billing.domain.entities import Plan, SubscriptionStatus
from microtools_core.runtime import get_event_bus


class StubGateway:
    def charge(self, customer_id: str, amount_cents: int, currency: str) -> str:
        return "tx_stub_1"


@pytest.mark.django_db
def test_billing_django_repo_and_audit_coupling() -> None:
    repo = DjangoBillingRepository()
    repo.save_plan(Plan(plan_id="starter", name="Starter", price_cents=1500))
    bus = get_event_bus()

    sub = SubscribeUseCase(repo=repo, gateway=StubGateway(), event_bus=bus).execute(
        SubscribeCommand(customer_id="cust-1", plan_id="starter")
    )
    assert sub.status == SubscriptionStatus.ACTIVE

    canceled = CancelSubscriptionUseCase(repo=repo, event_bus=bus).execute(
        sub.subscription_id
    )
    assert canceled.status == SubscriptionStatus.CANCELED

    actions = list(AuditLog.objects.values_list("action", flat=True))
    assert "billing.subscription_created" in actions
    assert "billing.subscription_canceled" in actions
