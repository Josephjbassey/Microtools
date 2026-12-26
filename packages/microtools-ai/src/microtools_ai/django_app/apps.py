from django.apps import AppConfig
from microtools_core.domain.manifest import PluginManifest
from microtools_core.runtime import get_registry


class MicrotoolsAiConfig(AppConfig):
    name = "microtools_ai.django_app"
    label = "microtools_ai"

    def ready(self) -> None:
        get_registry().register(
            PluginManifest(
                name="ai",
                version="0.1.0",
                publishes=("ai.completion_succeeded", "ai.completion_failed"),
            )
        )
