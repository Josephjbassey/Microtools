import pytest
from microtools_billing.adapters.gateways import (
    GatewayProvider,
    SmartPaymentRouter,
    detect_gateway_from_key,
)


def test_detect_gateway_from_key_prefixes() -> None:
    assert detect_gateway_from_key("sk_test_123") == (GatewayProvider.STRIPE, False)
    assert detect_gateway_from_key("sk_live_123") == (GatewayProvider.STRIPE, True)
    assert detect_gateway_from_key("FLWSECK_TEST-123") == (GatewayProvider.FLUTTERWAVE, False)
    assert detect_gateway_from_key("FLWSECK-123") == (GatewayProvider.FLUTTERWAVE, True)
    assert detect_gateway_from_key("ps_test_123") == (GatewayProvider.PAYSTACK, False)
    assert detect_gateway_from_key("ps_live_123") == (GatewayProvider.PAYSTACK, True)

    with pytest.raises(ValueError, match="Unrecognized"):
        detect_gateway_from_key("unknown_key")


def test_smart_router_switches_test_vs_live_and_falls_back() -> None:
    calls: list[tuple[GatewayProvider, str]] = []

    class FakeGateway:
        def __init__(self, provider: GatewayProvider, key: str) -> None:
            self.provider = provider
            self.key = key

        def charge(self, customer_id: str, amount_cents: int, currency: str) -> str:
            calls.append((self.provider, self.key))
            if self.provider == GatewayProvider.STRIPE:
                raise RuntimeError("Stripe timeout")
            return f"ok_{self.provider}_{self.key}"

    router = SmartPaymentRouter(
        test_keys={
            GatewayProvider.STRIPE: "sk_test_abc",
            GatewayProvider.PAYSTACK: "ps_test_xyz",
        },
        live_keys={
            GatewayProvider.STRIPE: "sk_live_abc",
            GatewayProvider.PAYSTACK: "ps_live_xyz",
        },
        is_production=True,
        primary=GatewayProvider.STRIPE,
        fallback=GatewayProvider.PAYSTACK,
        factory=FakeGateway,
    )

    tx = router.charge("cust-1", 5000, "USD")
    assert tx == "ok_paystack_ps_live_xyz"
    assert calls == [
        (GatewayProvider.STRIPE, "sk_live_abc"),
        (GatewayProvider.PAYSTACK, "ps_live_xyz"),
    ]
