from dataclasses import dataclass


@dataclass(frozen=True)
class PluginManifest:
    name: str
    version: str
    publishes: tuple[str, ...] = ()
    subscribes: tuple[str, ...] = ()
    