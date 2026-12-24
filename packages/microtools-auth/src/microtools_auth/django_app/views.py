import json

from django.http import HttpRequest, JsonResponse
from django.views.decorators.http import require_POST
from microtools_core.runtime import get_event_bus

from microtools_auth.adapters.django_repo import DjangoMagicLinkRepository
from microtools_auth.application.use_cases import (
    CreateMagicLinkCommand,
    CreateMagicLinkUseCase,
    VerifyMagicLinkUseCase,
)


@require_POST
def request_magic_link_view(request: HttpRequest) -> JsonResponse:
    data = json.loads(request.body or "{}")
    email = data.get("email", "")
    try:
        token, _ = CreateMagicLinkUseCase(
            repo=DjangoMagicLinkRepository(),
            event_bus=get_event_bus(),
        ).execute(CreateMagicLinkCommand(email=email))
    except ValueError as exc:
        return JsonResponse({"error": str(exc)}, status=400)
    return JsonResponse({"token_id": token.token_id, "email": token.email}, status=201)


@require_POST
def verify_magic_link_view(request: HttpRequest) -> JsonResponse:
    data = json.loads(request.body or "{}")
    raw_token = data.get("token", "")
    try:
        token = VerifyMagicLinkUseCase(
            repo=DjangoMagicLinkRepository(),
            event_bus=get_event_bus(),
        ).execute(raw_token)
    except ValueError as exc:
        return JsonResponse({"error": str(exc)}, status=400)
    return JsonResponse({"email": token.email, "verified": True})
