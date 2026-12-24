from django.apps import AppConfig

from microtools_core.domain.manifest import PluginManifest
from microtools_core.runtime import get_registry


class MicrotoolsSettingsConfig(AppConfig):
    name = "microtools_settings.django_app"
    label = "microtools_settings"

    def ready(self) -> None:
        get_registry().register(
            PluginManifest(
                name="settings",
                version="0.1.0",
                publishes=("settings.updated",),
            )
        )