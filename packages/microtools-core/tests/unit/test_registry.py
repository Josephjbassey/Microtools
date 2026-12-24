import pytest
from microtools_core.domain.exceptions import (
    PluginAlreadyRegisteredError,
    PluginNotFoundError,
)
from microtools_core.domain.manifest import PluginManifest
from microtools_core.registry import PluginRegistry


def test_register_get_and_list_all() -> None:
    registry = PluginRegistry()
    manifest = PluginManifest(name="audit", version="0.1.0", subscribes=("*",))

    registry.register(manifest)

    assert registry.get("audit") == manifest
    assert registry.list_all() == [manifest]


def test_duplicate_plugin_raises() -> None:
    registry = PluginRegistry()
    manifest = PluginManifest(name="audit", version="0.1.0")
    registry.register(manifest)

    with pytest.raises(PluginAlreadyRegisteredError):
        registry.register(manifest)


def test_missing_plugin_raises() -> None:
    registry = PluginRegistry()

    with pytest.raises(PluginNotFoundError):
        registry.get("nonexistent")