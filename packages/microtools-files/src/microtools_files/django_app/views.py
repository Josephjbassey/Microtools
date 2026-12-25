from django.http import HttpRequest, JsonResponse

from microtools_files.adapters.django_repo import DjangoFileRepository
from microtools_files.adapters.django_storage import DjangoFileStorage
from microtools_files.application.use_cases import GetFileUrlUseCase


def file_url_view(request: HttpRequest, file_id: str) -> JsonResponse:
    try:
        url = GetFileUrlUseCase(
            storage=DjangoFileStorage(),
            repo=DjangoFileRepository(),
        ).execute(file_id)
    except ValueError as exc:
        return JsonResponse({"error": str(exc)}, status=404)
    return JsonResponse({"file_id": file_id, "url": url})
