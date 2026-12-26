import json
from typing import Any

from django.http import HttpRequest, JsonResponse
from django.views.decorators.http import require_POST
from microtools_core.runtime import get_event_bus

from microtools_auth.adapters.django_repo import (
    DjangoMagicLinkRepository,
    DjangoPasswordHasher,
    DjangoPasswordResetRepository,
    DjangoUserRepository,
)
from microtools_auth.application.use_cases import (
    CreateMagicLinkCommand,
    CreateMagicLinkUseCase,
    RequestPasswordResetUseCase,
    ResetPasswordCommand,
    ResetPasswordUseCase,
    SignInCommand,
    SignInUseCase,
    SignUpCommand,
    SignUpUseCase,
    VerifyMagicLinkUseCase,
)


def _parse_json_body(request: HttpRequest) -> tuple[dict[str, Any] | None, JsonResponse | None]:
    if len(request.body) > 65_536:
        return None, JsonResponse({"error": "Request body too large"}, status=413)
    try:
        data = json.loads(request.body or "{}")
    except json.JSONDecodeError:
        return None, JsonResponse({"error": "Invalid JSON body"}, status=400)
    if not isinstance(data, dict):
        return None, JsonResponse({"error": "JSON object expected"}, status=400)
    return data, None


@require_POST
def request_magic_link_view(request: HttpRequest) -> JsonResponse:
    data, err = _parse_json_body(request)
    if err is not None or data is None:
        return err or JsonResponse({"error": "Invalid JSON"}, status=400)
    email = str(data.get("email", ""))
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
    data, err = _parse_json_body(request)
    if err is not None or data is None:
        return err or JsonResponse({"error": "Invalid JSON"}, status=400)
    raw_token = str(data.get("token", ""))
    try:
        token = VerifyMagicLinkUseCase(
            repo=DjangoMagicLinkRepository(),
            event_bus=get_event_bus(),
        ).execute(raw_token)
    except ValueError as exc:
        return JsonResponse({"error": str(exc)}, status=400)
    return JsonResponse({"email": token.email, "verified": True})


@require_POST
def signup_view(request: HttpRequest) -> JsonResponse:
    data, err = _parse_json_body(request)
    if err is not None or data is None:
        return err or JsonResponse({"error": "Invalid JSON"}, status=400)
    try:
        user = SignUpUseCase(
            users=DjangoUserRepository(),
            hasher=DjangoPasswordHasher(),
            event_bus=get_event_bus(),
        ).execute(
            SignUpCommand(
                email=str(data.get("email", "")),
                password=str(data.get("password", "")),
            )
        )
    except ValueError as exc:
        return JsonResponse({"error": str(exc)}, status=400)
    return JsonResponse({"user_id": user.user_id, "email": user.email}, status=201)


@require_POST
def signin_view(request: HttpRequest) -> JsonResponse:
    data, err = _parse_json_body(request)
    if err is not None or data is None:
        return err or JsonResponse({"error": "Invalid JSON"}, status=400)
    try:
        user = SignInUseCase(
            users=DjangoUserRepository(),
            hasher=DjangoPasswordHasher(),
            event_bus=get_event_bus(),
        ).execute(
            SignInCommand(
                email=str(data.get("email", "")),
                password=str(data.get("password", "")),
            )
        )
    except ValueError as exc:
        return JsonResponse({"error": str(exc)}, status=401)
    return JsonResponse({"user_id": user.user_id, "email": user.email})


@require_POST
def forgot_password_view(request: HttpRequest) -> JsonResponse:
    data, err = _parse_json_body(request)
    if err is not None or data is None:
        return err or JsonResponse({"error": "Invalid JSON"}, status=400)
    RequestPasswordResetUseCase(
        users=DjangoUserRepository(),
        resets=DjangoPasswordResetRepository(),
        event_bus=get_event_bus(),
    ).execute(str(data.get("email", "")))
    return JsonResponse({"sent": True})


@require_POST
def reset_password_view(request: HttpRequest) -> JsonResponse:
    data, err = _parse_json_body(request)
    if err is not None or data is None:
        return err or JsonResponse({"error": "Invalid JSON"}, status=400)
    try:
        ResetPasswordUseCase(
            users=DjangoUserRepository(),
            resets=DjangoPasswordResetRepository(),
            hasher=DjangoPasswordHasher(),
            event_bus=get_event_bus(),
        ).execute(
            ResetPasswordCommand(
                raw_token=str(data.get("token", "")),
                new_password=str(data.get("new_password", "")),
            )
        )
    except ValueError as exc:
        return JsonResponse({"error": str(exc)}, status=400)
    return JsonResponse({"reset": True})
