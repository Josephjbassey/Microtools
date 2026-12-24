from django.apps import AppConfig
from microtools_core.domain.manifest import PluginManifest
from microtools_core.runtime import get_registry


class MicrotoolsAuthConfig(AppConfig):
    name = "microtools_auth.django_app"
    label = "microtools_auth"

    def ready(self) -> None:
        get_registry().register(
            PluginManifest(
                name="auth",
                version="0.1.0",
                publishes=(
                    "auth.magic_link_requested",
                    "auth.login_succeeded",
                    "auth.api_key_created",
                ),
            )
        )
