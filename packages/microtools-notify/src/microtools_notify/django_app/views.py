from django.http import HttpRequest, JsonResponse

from microtools_notify.adapters.django_repo import DjangoNotificationRepository
from microtools_notify.application.use_cases import ListNotificationsUseCase


def list_for_recipient_view(request: HttpRequest) -> JsonResponse:
    recipient = request.GET.get("recipient", "").strip()
    if not recipient:
        return JsonResponse({"error": "recipient query parameter is required"}, status=400)

    use_case = ListNotificationsUseCase(repo=DjangoNotificationRepository())
    notifications = use_case.execute(recipient=recipient)
    return JsonResponse(
        {
            "notifications": [
                {
                    "notification_id": n.notification_id,
                    "recipient": n.recipient,
                    "channel": str(n.channel),
                    "subject": n.subject,
                    "status": str(n.status),
                    "created_at": n.created_at.isoformat(),
                }
                for n in notifications
            ]
        }
    )
