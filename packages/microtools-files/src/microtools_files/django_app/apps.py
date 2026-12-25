from django.apps import AppConfig
from microtools_core.domain.manifest import PluginManifest
from microtools_core.runtime import get_registry


class MicrotoolsFilesConfig(AppConfig):
    name = "microtools_files.django_app"
    label = "microtools_files"

    def ready(self) -> None:
        get_registry().register(
            PluginManifest(
                name="files",
                version="0.1.0",
                publishes=("files.uploaded", "files.deleted"),
            )
        )
