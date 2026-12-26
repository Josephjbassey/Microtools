# microtools-billing

Plans, subscriptions, multi-gateway payment routing (Stripe, Paystack, Flutterwave), and usage-based credit ledger.

## Installation & Setup
```bash
pip install microtools-billing
```
```python
INSTALLED_APPS = [..., "microtools_billing.django_app"]
```

## Use Cases & Functions

### Subscriptions (`SubscribeUseCase`, `CancelSubscriptionUseCase`)
Charges non-free plans via `PaymentGatewayPort`, persists `Subscription`, and emits `billing.subscription_created` / `billing.subscription_canceled`.

### Multi-Gateway Routing (`SmartPaymentRouter`, `detect_gateway_from_key`)
Automatically switches between `test_keys` and `live_keys` based on `is_production`, and falls back to a secondary gateway on failure:
```python
from microtools_billing.adapters.gateways import GatewayProvider, SmartPaymentRouter

router = SmartPaymentRouter(
    test_keys={GatewayProvider.STRIPE: "sk_test_...", GatewayProvider.PAYSTACK: "ps_test_..."},
    live_keys={GatewayProvider.STRIPE: "sk_live_...", GatewayProvider.PAYSTACK: "ps_live_..."},
    is_production=not settings.DEBUG,
    primary=GatewayProvider.STRIPE,
    fallback=GatewayProvider.PAYSTACK,
)
```

### Credit Ledger (`GrantCreditsUseCase`, `ConsumeCreditsUseCase`, `GetCreditBalanceUseCase`)
Append-only credit ledger (`DjangoCreditLedger`). `ConsumeCreditsUseCase` raises `InsufficientCreditsError` if balance is too low and emits `billing.credits_consumed` / `billing.credits_depleted`.
