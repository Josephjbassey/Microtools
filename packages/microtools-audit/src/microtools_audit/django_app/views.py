from django.http import HttpRequest, JsonResponse

from microtools_audit.adapters.django_repo import DjangoAuditRepository
from microtools_audit.application.use_cases import ListRecentAuditsUseCase


def recent_audits(request: HttpRequest) -> JsonResponse:
    if not request.user.is_authenticated:
        return JsonResponse({"error": "Authentication required"}, status=401)
    if not request.user.is_staff:
        return JsonResponse({"error": "Forbidden"}, status=403)

    raw_limit = request.GET.get("limit", "50")
    try:
        limit = int(raw_limit)
        if limit <= 0 or limit > 500:
            raise ValueError("limit must be between 1 and 500")
    except ValueError:
        return JsonResponse({"error": "limit must be a positive integer (1..500)"}, status=400)

    entries = ListRecentAuditsUseCase(repo=DjangoAuditRepository()).execute(limit=limit)
    data = [
        {
            "entry_id": e.entry_id,
            "action": e.action,
            "actor_id": e.actor_id,
            "subject_id": e.subject_id,
            "metadata": e.metadata,
            "occurred_at": e.occurred_at.isoformat(),
        }
        for e in entries
    ]
    return JsonResponse({"results": data})
