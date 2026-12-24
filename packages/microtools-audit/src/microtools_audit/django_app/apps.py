from django.apps import AppConfig
from microtools_core.domain.manifest import PluginManifest
from microtools_core.runtime import get_event_bus, get_registry


class MicrotoolsAuditConfig(AppConfig):
    name = "microtools_audit.django_app"
    label = "microtools_audit"

    def ready(self) -> None:
        from microtools_audit.adapters.django_repo import DjangoAuditRepository
        from microtools_audit.adapters.event_handlers import make_audit_event_handler
        from microtools_audit.application.use_cases import RecordAuditUseCase

        repo = DjangoAuditRepository()
        use_case = RecordAuditUseCase(repo=repo)
        handler = make_audit_event_handler(use_case)

        get_registry().register(
            PluginManifest(name="audit", version="0.1.0", subscribes=("*",))
        )
        get_event_bus().subscribe("*", handler)