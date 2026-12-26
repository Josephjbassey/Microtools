# microtools-settings

Dynamic runtime configuration and feature-flag plugin for Django with optional caching.

## Installation & Setup
```bash
pip install microtools-settings
```
```python
INSTALLED_APPS = [..., "microtools_settings.django_app"]
urlpatterns = [..., path("settings/", include("microtools_settings.django_app.urls"))]
```

## Use Cases & Functions

### `SetSettingUseCase(repo, cache=None, event_bus=None)`
Creates or updates a setting, refreshes/invalidates cache, and emits `settings.updated`.
```python
from microtools_core.runtime import get_event_bus
from microtools_settings.adapters.django_repo import DjangoSettingsRepository
from microtools_settings.application.use_cases import SetSettingCommand, SetSettingUseCase

SetSettingUseCase(repo=DjangoSettingsRepository(), event_bus=get_event_bus()).execute(
    SetSettingCommand(key="beta_dashboard", value=True, actor_id="admin-1")
)
```

### `GetSettingUseCase(repo, cache=None)`
Checks cache first, falls back to DB, and returns `default` if not found.
```python
val = GetSettingUseCase(repo=DjangoSettingsRepository()).execute("beta_dashboard", default=False)
```

### `IsFeatureEnabledUseCase(get_setting)`
Boolean convenience wrapper for feature flags:
```python
enabled = IsFeatureEnabledUseCase(GetSettingUseCase(DjangoSettingsRepository())).execute("beta_dashboard")
```

## Security
- `GET /settings/<key>/` requires an authenticated **staff** user (`401`/`403`).
