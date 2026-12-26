import json
from enum import StrEnum
from urllib import parse as urllib_parse
from urllib import request as urllib_request

from microtools_billing.application.ports import PaymentGatewayPort


class GatewayProvider(StrEnum):
    STRIPE = "stripe"
    PAYSTACK = "paystack"
    FLUTTERWAVE = "flutterwave"


def detect_gateway_from_key(api_key: str) -> tuple[GatewayProvider, bool]:
    """Infer (provider, is_live) from an API key prefix."""
    key = api_key.strip()
    if key.startswith("FLWSECK_TEST-"):
        return GatewayProvider.FLUTTERWAVE, False
    if key.startswith("FLWSECK-"):
        return GatewayProvider.FLUTTERWAVE, True
    if key.startswith("ps_test_"):
        return GatewayProvider.PAYSTACK, False
    if key.startswith("ps_live_"):
        return GatewayProvider.PAYSTACK, True
    if key.startswith("sk_test_"):
        return GatewayProvider.STRIPE, False
    if key.startswith("sk_live_"):
        return GatewayProvider.STRIPE, True
    raise ValueError("Unrecognized payment gateway API key prefix.")


class StripeGateway:
    def __init__(self, api_key: str, timeout: float = 10.0) -> None:
        self._api_key = api_key
        self._timeout = timeout

    def charge(self, customer_id: str, amount_cents: int, currency: str) -> str:
        body = urllib_parse.urlencode(
            {
                "amount": str(amount_cents),
                "currency": currency.lower(),
                "customer": customer_id,
                "confirm": "true",
            }
        ).encode("utf-8")
        req = urllib_request.Request(
            "https://api.stripe.com/v1/payment_intents",
            data=body,
            headers={"Authorization": f"Bearer {self._api_key}"},
            method="POST",
        )
        with urllib_request.urlopen(req, timeout=self._timeout) as resp:
            data = json.loads(resp.read().decode("utf-8"))
            return str(data["id"])


class PaystackGateway:
    def __init__(self, api_key: str, timeout: float = 10.0) -> None:
        self._api_key = api_key
        self._timeout = timeout

    def charge(self, customer_id: str, amount_cents: int, currency: str) -> str:
        body = json.dumps(
            {
                "email": customer_id,
                "amount": amount_cents,
                "currency": currency.upper(),
            }
        ).encode("utf-8")
        req = urllib_request.Request(
            "https://api.paystack.co/transaction/initialize",
            data=body,
            headers={
                "Authorization": f"Bearer {self._api_key}",
                "Content-Type": "application/json",
            },
            method="POST",
        )
        with urllib_request.urlopen(req, timeout=self._timeout) as resp:
            data = json.loads(resp.read().decode("utf-8"))
            return str(data["data"]["reference"])


class FlutterwaveGateway:
    def __init__(self, api_key: str, timeout: float = 10.0) -> None:
        self._api_key = api_key
        self._timeout = timeout

    def charge(self, customer_id: str, amount_cents: int, currency: str) -> str:
        body = json.dumps(
            {
                "tx_ref": f"mt_{customer_id}_{amount_cents}",
                "amount": amount_cents / 100,
                "currency": currency.upper(),
                "customer": {"email": customer_id},
            }
        ).encode("utf-8")
        req = urllib_request.Request(
            "https://api.flutterwave.com/v3/payments",
            data=body,
            headers={
                "Authorization": f"Bearer {self._api_key}",
                "Content-Type": "application/json",
            },
            method="POST",
        )
        with urllib_request.urlopen(req, timeout=self._timeout) as resp:
            data = json.loads(resp.read().decode("utf-8"))
            return str(data.get("data", {}).get("link", "flw_tx"))


def build_gateway(provider: GatewayProvider, api_key: str) -> PaymentGatewayPort:
    if provider == GatewayProvider.STRIPE:
        return StripeGateway(api_key)
    if provider == GatewayProvider.PAYSTACK:
        return PaystackGateway(api_key)
    return FlutterwaveGateway(api_key)


class SmartPaymentRouter:
    """Routes charges to test/live keys based on environment with automatic fallback."""

    def __init__(
        self,
        test_keys: dict[GatewayProvider, str],
        live_keys: dict[GatewayProvider, str] | None = None,
        is_production: bool = False,
        primary: GatewayProvider | None = None,
        fallback: GatewayProvider | None = None,
        factory: object | None = None,
    ) -> None:
        self._keys = (live_keys or {}) if is_production else test_keys
        self._is_production = is_production
        self._primary = primary or next(iter(self._keys))
        self._fallback = fallback
        self._factory = factory or build_gateway

    def active_key(self, provider: GatewayProvider) -> str:
        key = self._keys.get(provider)
        if not key:
            mode = "live" if self._is_production else "test"
            raise ValueError(f"No {mode} API key configured for '{provider}'.")
        return key

    def charge(self, customer_id: str, amount_cents: int, currency: str) -> str:
        make_gw = self._factory
        assert callable(make_gw)
        primary_gw: PaymentGatewayPort = make_gw(
            self._primary, self.active_key(self._primary)
        )
        try:
            return primary_gw.charge(customer_id, amount_cents, currency)
        except Exception:
            if self._fallback is None:
                raise
            fallback_gw: PaymentGatewayPort = make_gw(
                self._fallback, self.active_key(self._fallback)
            )
            return fallback_gw.charge(customer_id, amount_cents, currency)
