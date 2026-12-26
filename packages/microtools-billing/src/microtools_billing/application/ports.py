from typing import Protocol

from microtools_billing.domain.entities import Plan, Subscription


class PaymentGatewayPort(Protocol):
    def charge(self, customer_id: str, amount_cents: int, currency: str) -> str: ...


class BillingRepositoryPort(Protocol):
    def save_plan(self, plan: Plan) -> Plan: ...

    def get_plan(self, plan_id: str) -> Plan | None: ...

    def save_subscription(self, sub: Subscription) -> Subscription: ...

    def get_subscription(self, subscription_id: str) -> Subscription | None: ...
from microtools_billing.domain.entities import CreditTransaction


class CreditLedgerPort(Protocol):
    def record(self, tx: CreditTransaction) -> CreditTransaction: ...

    def get_balance(self, account_id: str) -> int: ...
