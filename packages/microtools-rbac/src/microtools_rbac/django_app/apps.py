from django.apps import AppConfig
from microtools_core.domain.manifest import PluginManifest
from microtools_core.runtime import get_event_bus, get_registry


class MicrotoolsRbacConfig(AppConfig):
    name = "microtools_rbac.django_app"
    label = "microtools_rbac"

    def ready(self) -> None:
        from microtools_rbac.adapters.django_repo import DjangoRbacRepository
        from microtools_rbac.adapters.event_handlers import make_default_role_handler
        from microtools_rbac.application.use_cases import AssignRoleUseCase

        bus = get_event_bus()
        repo = DjangoRbacRepository()
        use_case = AssignRoleUseCase(repo=repo, event_bus=bus)
        handler = make_default_role_handler(use_case, repo=repo)

        get_registry().register(
            PluginManifest(
                name="rbac",
                version="0.1.0",
                publishes=("rbac.role_assigned",),
                subscribes=("auth.user_registered",),
            )
        )
        bus.subscribe("auth.user_registered", handler)
