from django.http import HttpRequest, JsonResponse

from microtools_settings.adapters.django_repo import DjangoSettingsRepository
from microtools_settings.application.use_cases import GetSettingUseCase

_MISSING = object()


def get_setting_view(request: HttpRequest, key: str) -> JsonResponse:
    if not request.user.is_authenticated:
        return JsonResponse({"error": "Authentication required"}, status=401)
    if not request.user.is_staff:
        return JsonResponse({"error": "Forbidden"}, status=403)

    use_case = GetSettingUseCase(repo=DjangoSettingsRepository())
    value = use_case.execute(key=key, default=_MISSING)
    if value is _MISSING:
        return JsonResponse({"error": f"Setting '{key}' not found"}, status=404)
    return JsonResponse({"key": key, "value": value})
