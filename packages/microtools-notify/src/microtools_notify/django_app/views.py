from django.http import HttpRequest, JsonResponse

from microtools_notify.adapters.django_repo import DjangoNotificationRepository
from microtools_notify.application.use_cases import ListNotificationsUseCase


def list_for_recipient_view(request: HttpRequest) -> JsonResponse:
    if not request.user.is_authenticated:
        return JsonResponse({"error": "Authentication required"}, status=401)

    recipient = request.GET.get("recipient", "").strip()
    if not recipient:
        return JsonResponse({"error": "recipient query parameter is required"}, status=400)

    user_identifiers = {
        str(request.user.pk),
        getattr(request.user, "email", ""),
    }
    if not request.user.is_staff and recipient not in user_identifiers:
        return JsonResponse({"error": "Forbidden"}, status=403)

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
