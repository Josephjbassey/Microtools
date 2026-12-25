from dataclasses import dataclass
from datetime import datetime
from enum import StrEnum


class SubscriptionStatus(StrEnum):
    ACTIVE = "active"
    CANCELED = "canceled"
    PAST_DUE = "past_due"


@dataclass(frozen=True)
class Plan:
    plan_id: str
    name: str
    price_cents: int
    currency: str = "USD"

    def __post_init__(self) -> None:
        if not self.name.strip():
            raise ValueError("Plan name cannot be empty.")
        if self.price_cents < 0:
            raise ValueError("price_cents cannot be negative.")


@dataclass(frozen=True)
class Subscription:
    subscription_id: str
    customer_id: str
    plan_id: str
    status: SubscriptionStatus
    started_at: datetime
    canceled_at: datetime | None = None
