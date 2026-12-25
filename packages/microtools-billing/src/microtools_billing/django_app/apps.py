from django.apps import AppConfig
from microtools_core.domain.manifest import PluginManifest
from microtools_core.runtime import get_registry


class MicrotoolsBillingConfig(AppConfig):
    name = "microtools_billing.django_app"
    label = "microtools_billing"

    def ready(self) -> None:
        get_registry().register(
            PluginManifest(
                name="billing",
                version="0.1.0",
                publishes=(
                    "billing.subscription_created",
                    "billing.subscription_canceled",
                ),
            )
        )
