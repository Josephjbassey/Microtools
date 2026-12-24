from microtools_core.adapters.in_memory_event_bus import InMemoryEventBus
from microtools_core.ports.event_bus import EventBusPort
from microtools_core.registry import PluginRegistry

_registry: PluginRegistry = PluginRegistry()
_event_bus: EventBusPort = InMemoryEventBus()


def get_registry() -> PluginRegistry:
    return _registry


def get_event_bus() -> EventBusPort:
    return _event_bus


def reset_runtime() -> None:
    """Reset global singletons (intended for test isolation)."""
    global _registry, _event_bus
    _registry = PluginRegistry()
    _event_bus = InMemoryEventBus()