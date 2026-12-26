import pytest
from django.contrib.auth.models import User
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
    SetSettingUseCase(repo=repo, event_bus=get_event_bus()).execute(
        SetSettingCommand(key="site_name", value="Microtools", actor_id="admin-1")
    )

    assert GetSettingUseCase(repo=repo).execute("site_name") == "Microtools"
    assert AuditLog.objects.filter(action="settings.updated").exists()


@pytest.mark.django_db
def test_get_setting_endpoint_requires_staff_and_returns_json(client: Client) -> None:
    SetSettingUseCase(repo=DjangoSettingsRepository()).execute(
        SetSettingCommand(key="beta_ui", value=True)
    )

    assert client.get("/settings/beta_ui/").status_code == 401

    regular = User.objects.create_user(username="reg", password="pw")
    client.force_login(regular)
    assert client.get("/settings/beta_ui/").status_code == 403

    staff = User.objects.create_user(username="staff", password="pw", is_staff=True)
    client.force_login(staff)
    resp = client.get("/settings/beta_ui/")
    assert resp.status_code == 200
    assert resp.json() == {"key": "beta_ui", "value": True}

    missing = client.get("/settings/nonexistent/")
    assert missing.status_code == 404
