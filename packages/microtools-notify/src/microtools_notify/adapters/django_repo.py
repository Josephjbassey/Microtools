from microtools_notify.django_app.models import NotificationLog
from microtools_notify.domain.entities import (
    Notification,
    NotificationChannel,
    NotificationStatus,
)


class DjangoNotificationRepository:
    """Persists and queries Notification entities using Django ORM."""

    @staticmethod
    def _to_entity(row: NotificationLog) -> Notification:
        return Notification(
            notification_id=row.notification_id,
            recipient=row.recipient,
            channel=NotificationChannel(row.channel),
            subject=row.subject,
            body=row.body,
            status=NotificationStatus(row.status),
            created_at=row.created_at,
            metadata=dict(row.metadata),
        )

    def save(self, notification: Notification) -> Notification:
        row = NotificationLog.objects.create(
            notification_id=notification.notification_id,
            recipient=notification.recipient,
            channel=str(notification.channel),
            subject=notification.subject,
            body=notification.body,
            status=str(notification.status),
            metadata=notification.metadata,
            created_at=notification.created_at,
        )
        return self._to_entity(row)

    def list_for_recipient(
        self, recipient: str, limit: int = 50
    ) -> list[Notification]:
        rows = NotificationLog.objects.filter(recipient=recipient)[:limit]
        return [self._to_entity(row) for row in rows]
