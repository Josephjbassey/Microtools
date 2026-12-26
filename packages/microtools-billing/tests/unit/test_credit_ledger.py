import pytest
from microtools_billing.application.use_cases import (
    ConsumeCreditsUseCase,
    GetCreditBalanceUseCase,
    GrantCreditsUseCase,
    InsufficientCreditsError,
)
from microtools_billing.domain.entities import CreditTransaction
from microtools_core.adapters.in_memory_event_bus import InMemoryEventBus
from microtools_core.domain.events import DomainEvent


class InMemoryCreditLedger:
    def __init__(self) -> None:
        self._txs: list[CreditTransaction] = []

    def record(self, tx: CreditTransaction) -> CreditTransaction:
        self._txs.append(tx)
        return tx

    def get_balance(self, account_id: str) -> int:
        return sum(t.delta for t in self._txs if t.account_id == account_id)

    def consume_atomic(self, tx: CreditTransaction) -> int:
        current = self.get_balance(tx.account_id)
        if current < -tx.delta:
            raise InsufficientCreditsError(
                f"Insufficient credits: have {current}, need {-tx.delta}."
            )
        self._txs.append(tx)
        return current + tx.delta


def test_grant_consume_and_deplete_credits() -> None:
    ledger = InMemoryCreditLedger()
    bus = InMemoryEventBus()
    events: list[DomainEvent] = []
    bus.subscribe("*", events.append)

    assert GrantCreditsUseCase(ledger=ledger, event_bus=bus).execute("org-1", 100) == 100
    assert ConsumeCreditsUseCase(ledger=ledger, event_bus=bus).execute("org-1", 100) == 0
    assert GetCreditBalanceUseCase(ledger=ledger).execute("org-1") == 0
    assert [e.name for e in events] == [
        "billing.credits_granted",
        "billing.credits_consumed",
        "billing.credits_depleted",
    ]


def test_consume_more_than_balance_raises() -> None:
    ledger = InMemoryCreditLedger()
    GrantCreditsUseCase(ledger=ledger).execute("org-1", 10)
    with pytest.raises(InsufficientCreditsError):
        ConsumeCreditsUseCase(ledger=ledger).execute("org-1", 20)
