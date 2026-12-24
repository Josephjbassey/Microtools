from microtools_core.domain.exceptions import (
    PluginAlreadyRegisteredError,
    PluginNotFoundError,
)
from microtools_core.domain.manifest import PluginManifest


class PluginRegistry:
    def __init__(self) -> None:
        self._plugins: dict[str, PluginManifest] = {}

    def register(self, manifest: PluginManifest) -> None:
        if manifest.name in self._plugins:
            raise PluginAlreadyRegisteredError(
                f"Plugin '{manifest.name}' is already registered."
            )
        self._plugins[manifest.name] = manifest

    def get(self, name: str) -> PluginManifest:
        try:
            return self._plugins[name]
        except KeyError as exc:
            raise PluginNotFoundError(f"Plugin '{name}' is not registered.") from exc

    def list_all(self) -> list[PluginManifest]:
        return list(self._plugins.values())