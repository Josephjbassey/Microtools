from django.core.mail import send_mail

from microtools_notify.domain.entities import Notification, NotificationChannel


class DjangoEmailSender:
    """Sends email notifications via Django's configured email backend."""

    def send(self, notification: Notification) -> None:
        if notification.channel != NotificationChannel.EMAIL:
            raise ValueError(
                f"DjangoEmailSender only supports 'email', got '{notification.channel}'."
            )
        send_mail(
            subject=notification.subject,
            message=notification.body,
            from_email=None,
            recipient_list=[notification.recipient],
            fail_silently=False,
        )
