from microtools_notify.domain.entities import Notification, NotificationChannel


class InAppNotificationSender:
    """In-app notification sender (persistence is handled by NotificationRepositoryPort)."""

    def send(self, notification: Notification) -> None:
        if notification.channel != NotificationChannel.IN_APP:
            raise ValueError(
                f"InAppNotificationSender only supports 'in_app', got '{notification.channel}'."
            )
