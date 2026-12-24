from django.apps import AppConfig
from microtools_core.domain.manifest import PluginManifest
from microtools_core.runtime import get_event_bus, get_registry


class MicrotoolsNotifyConfig(AppConfig):
    name = "microtools_notify.django_app"
    label = "microtools_notify"

    def ready(self) -> None:
        from microtools_notify.adapters.django_email import DjangoEmailSender
        from microtools_notify.adapters.django_repo import DjangoNotificationRepository
        from microtools_notify.adapters.event_handlers import (
            make_welcome_notification_handler,
        )
        from microtools_notify.application.use_cases import SendNotificationUseCase

        bus = get_event_bus()
        use_case = SendNotificationUseCase(
            sender=DjangoEmailSender(),
            repo=DjangoNotificationRepository(),
            event_bus=bus,
        )
        handler = make_welcome_notification_handler(use_case)

        get_registry().register(
            PluginManifest(
                name="notify",
                version="0.1.0",
                publishes=("notify.sent",),
                subscribes=("auth.user_registered",),
            )
        )
        bus.subscribe("auth.user_registered", handler)
