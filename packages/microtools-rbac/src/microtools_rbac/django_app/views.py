from django.http import HttpRequest, JsonResponse

from microtools_rbac.adapters.django_repo import DjangoRbacRepository
from microtools_rbac.application.use_cases import CheckPermissionUseCase


def check_permission_view(request: HttpRequest) -> JsonResponse:
    subject_id = request.GET.get("subject_id", "").strip()
    permission = request.GET.get("permission", "").strip()
    scope = request.GET.get("scope", "*").strip() or "*"
    if not subject_id or not permission:
        return JsonResponse(
            {"error": "subject_id and permission query parameters are required"},
            status=400,
        )
    allowed = CheckPermissionUseCase(repo=DjangoRbacRepository()).execute(
        subject_id=subject_id,
        permission=permission,
        scope=scope,
    )
    return JsonResponse(
        {
            "subject_id": subject_id,
            "permission": permission,
            "scope": scope,
            "allowed": allowed,
        }
    )
