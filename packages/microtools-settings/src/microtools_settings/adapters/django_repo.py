from microtools_settings.django_app.models import RuntimeSetting
from microtools_settings.domain.entities import SettingEntry


class DjangoSettingsRepository:
    """Persists and queries RuntimeSetting records using Django ORM."""

    @staticmethod
    def _to_entity(row: RuntimeSetting) -> SettingEntry:
        return SettingEntry(
            key=row.key,
            value=row.value,
            description=row.description,
            updated_at=row.updated_at,
        )

    def get(self, key: str) -> SettingEntry | None:
        row = RuntimeSetting.objects.filter(key=key).first()
        return self._to_entity(row) if row else None

    def set(self, entry: SettingEntry) -> SettingEntry:
        row, _ = RuntimeSetting.objects.update_or_create(
            key=entry.key,
            defaults={
                "value": entry.value,
                "description": entry.description,
            },
        )
        return self._to_entity(row)

    def list_all(self) -> list[SettingEntry]:
        return [self._to_entity(row) for row in RuntimeSetting.objects.all()]