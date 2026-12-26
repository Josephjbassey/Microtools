from django.apps import AppConfig
from microtools_core.domain.manifest import PluginManifest
from microtools_core.runtime import get_registry


class MicrotoolsRatelimitConfig(AppConfig):
    name = "microtools_ratelimit.django_app"
    label = "microtools_ratelimit"

    def ready(self) -> None:
        get_registry().register(
            PluginManifest(
                name="ratelimit",
                version="0.1.0",
                publishes=("ratelimit.exceeded",),
            )
        )
