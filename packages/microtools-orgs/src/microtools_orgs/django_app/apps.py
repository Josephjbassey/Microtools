from django.apps import AppConfig
from microtools_core.domain.manifest import PluginManifest
from microtools_core.runtime import get_registry


class MicrotoolsOrgsConfig(AppConfig):
    name = "microtools_orgs.django_app"
    label = "microtools_orgs"

    def ready(self) -> None:
        get_registry().register(
            PluginManifest(
                name="orgs",
                version="0.1.0",
                publishes=("orgs.created", "orgs.invite_created", "orgs.member_added"),
            )
        )
