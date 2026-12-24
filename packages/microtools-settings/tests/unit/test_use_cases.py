import pytest
from microtools_core.adapters.in_memory_event_bus import InMemoryEventBus
from microtools_core.domain.events import DomainEvent
from microtools_settings.application.use_cases import (
    GetSettingUseCase,
    IsFeatureEnabledUseCase,
    SetSettingCommand,
    SetSettingUseCase,
)
from microtools_settings.domain.entities import SettingEntry


class InMemorySettingsRepository:
    def __init__(self) -> None:
        self._store: dict[str, SettingEntry] = {}

    def get(self, key: str) -> SettingEntry | None:
        return self._store.get(key)

    def set(self, entry: SettingEntry) -> SettingEntry:
        self._store[entry.key] = entry
        return entry

    def list_all(self) -> list[SettingEntry]:
        return list(self._store.values())


class InMemorySettingsCache:
    def __init__(self) -> None:
        self._cache: dict[str, SettingEntry] = {}

    def get(self, key: str) -> SettingEntry | None:
        return self._cache.get(key)

    def set(self, entry: SettingEntry) -> None:
        self._cache[entry.key] = entry

    def invalidate(self, key: str) -> None:
        self._cache.pop(key, None)


def test_set_and_get_setting_with_event_emission() -> None:
    repo = InMemorySettingsRepository()
    cache = InMemorySettingsCache()
    bus = InMemoryEventBus()
    events: list[DomainEvent] = []
    bus.subscribe("settings.updated", events.append)

    set_uc = SetSettingUseCase(repo=repo, cache=cache, event_bus=bus)
    get_uc = GetSettingUseCase(repo=repo, cache=cache)

    saved = set_uc.execute(
        SetSettingCommand(
            key="site.maintenance_mode",
            value=True,
            description="Enable maintenance banner",
            actor_id="admin-1",
        )
    )

    assert saved.key == "site.maintenance_mode"
    assert get_uc.execute("site.maintenance_mode") is True
    assert len(events) == 1
    assert events[0].payload["actor_id"] == "admin-1"


def test_get_setting_returns_default_when_missing() -> None:
    repo = InMemorySettingsRepository()
    get_uc = GetSettingUseCase(repo=repo)

    assert get_uc.execute("missing.key", default="fallback") == "fallback"


def test_get_setting_populates_cache_on_miss() -> None:
    repo = InMemorySettingsRepository()
    cache = InMemorySettingsCache()
    SetSettingUseCase(repo=repo).execute(SetSettingCommand(key="app.name", value="Microtools"))

    get_uc = GetSettingUseCase(repo=repo, cache=cache)
    assert cache.get("app.name") is None
    assert get_uc.execute("app.name") == "Microtools"
    assert cache.get("app.name") is not None


def test_is_feature_enabled_use_case() -> None:
    repo = InMemorySettingsRepository()
    set_uc = SetSettingUseCase(repo=repo)
    get_uc = GetSettingUseCase(repo=repo)
    feature_uc = IsFeatureEnabledUseCase(get_setting=get_uc)

    assert feature_uc.execute("flags.new_ui", default=False) is False
    set_uc.execute(SetSettingCommand(key="flags.new_ui", value=True))
    assert feature_uc.execute("flags.new_ui", default=False) is True


def test_set_setting_rejects_empty_key() -> None:
    repo = InMemorySettingsRepository()
    set_uc = SetSettingUseCase(repo=repo)

    with pytest.raises(ValueError, match="cannot be empty"):
        set_uc.execute(SetSettingCommand(key="   ", value=123))
