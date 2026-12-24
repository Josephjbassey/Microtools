from dataclasses import dataclass
from datetime import UTC, datetime
from typing import Any

from microtools_core.domain.events import DomainEvent
from microtools_core.ports.event_bus import EventBusPort

from microtools_settings.application.ports import (
    SettingsCachePort,
    SettingsRepositoryPort,
)
from microtools_settings.domain.entities import SettingEntry


@dataclass(frozen=True)
class SetSettingCommand:
    key: str
    value: Any
    description: str = ""
    actor_id: str | None = None


class SetSettingUseCase:
    def __init__(
        self,
        repo: SettingsRepositoryPort,
        cache: SettingsCachePort | None = None,
        event_bus: EventBusPort | None = None,
    ) -> None:
        self._repo = repo
        self._cache = cache
        self._event_bus = event_bus

    def execute(self, cmd: SetSettingCommand) -> SettingEntry:
        entry = SettingEntry(
            key=cmd.key,
            value=cmd.value,
            description=cmd.description,
            updated_at=datetime.now(UTC),
        )
        saved = self._repo.set(entry)
        if self._cache is not None:
            self._cache.invalidate(saved.key)
            self._cache.set(saved)
        if self._event_bus is not None:
            self._event_bus.publish(
                DomainEvent(
                    name="settings.updated",
                    payload={
                        "key": saved.key,
                        "value": saved.value,
                        "actor_id": cmd.actor_id,
                    },
                    source_plugin="settings",
                )
            )
        return saved


class GetSettingUseCase:
    def __init__(
        self,
        repo: SettingsRepositoryPort,
        cache: SettingsCachePort | None = None,
    ) -> None:
        self._repo = repo
        self._cache = cache

    def execute(self, key: str, default: Any = None) -> Any:
        if self._cache is not None:
            cached = self._cache.get(key)
            if cached is not None:
                return cached.value

        entry = self._repo.get(key)
        if entry is None:
            return default

        if self._cache is not None:
            self._cache.set(entry)
        return entry.value


class IsFeatureEnabledUseCase:
    def __init__(self, get_setting: GetSettingUseCase) -> None:
        self._get_setting = get_setting

    def execute(self, flag_key: str, default: bool = False) -> bool:
        return bool(self._get_setting.execute(flag_key, default=default))
