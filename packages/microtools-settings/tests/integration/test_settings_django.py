import pytest
from django.test import Client

from microtools_audit.django_app.models import AuditLog
from microtools_core.runtime import get_event_bus
from microtools_settings.adapters.django_repo import DjangoSettingsRepository
from microtools_settings.application.use_cases import (
    GetSettingUseCase,
    SetSettingCommand,
    SetSettingUseCase,
)


@pytest.mark.django_db
def test_set_and_get_setting_with_django_repo() -> None:
    repo = DjangoSettingsRepository()
    set_uc = SetSettingUseCase(repo=repo, event_bus=get_event_bus())
    get_uc = GetSettingUseCase(repo=repo)

    set_uc.execute(
        SetSettingCommand(
            key="feature.new_ui",
            value=True,
            actor_id="admin-1",
        )
    )

    assert get_uc.execute("feature.new_ui") is True
    assert AuditLog.objects.filter(action="settings.updated").exists()


@pytest.mark.django_db
def test_get_setting_endpoint_returns_json_and_404(client: Client) -> None:
    repo = DjangoSettingsRepository()
    SetSettingUseCase(repo=repo).execute(
        SetSettingCommand(key="site_name", value="Microtools")
    )

    ok_res = client.get("/settings/site_name/")
    assert ok_res.status_code == 200
    assert ok_res.json() == {"key": "site_name", "value": "Microtools"}

    missing_res = client.get("/settings/does_not_exist/")
    assert missing_res.status_code == 404