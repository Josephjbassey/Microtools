from django.apps import AppConfig
from microtools_core.domain.manifest import PluginManifest
from microtools_core.runtime import get_event_bus, get_registry


class MicrotoolsWebhooksConfig(AppConfig):
    name = "microtools_webhooks.django_app"
    label = "microtools_webhooks"

    def ready(self) -> None:
        from microtools_webhooks.adapters.django_repo import DjangoWebhookRepository
        from microtools_webhooks.adapters.event_handlers import (
            make_webhook_event_handler,
        )
        from microtools_webhooks.adapters.urllib_dispatcher import UrllibHttpDispatcher
        from microtools_webhooks.application.use_cases import DispatchWebhookUseCase

        use_case = DispatchWebhookUseCase(
            repo=DjangoWebhookRepository(),
            dispatcher=UrllibHttpDispatcher(),
        )
        get_registry().register(
            PluginManifest(
                name="webhooks",
                version="0.1.0",
                subscribes=("*",),
            )
        )
        get_event_bus().subscribe("*", make_webhook_event_handler(use_case))
