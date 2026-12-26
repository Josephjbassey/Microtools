from pathlib import Path

import pytest
from django.contrib.auth.models import User
from django.test import Client, override_settings
from microtools_audit.django_app.models import AuditLog
from microtools_core.runtime import get_event_bus
from microtools_files.adapters.django_repo import DjangoFileRepository
from microtools_files.adapters.django_storage import DjangoFileStorage
from microtools_files.application.use_cases import (
    DeleteFileUseCase,
    UploadFileCommand,
    UploadFileUseCase,
)


@pytest.mark.django_db
def test_upload_url_and_delete_with_django_storage(tmp_path: Path, client: Client) -> None:
    owner = User.objects.create_user(username="owner", password="pw")
    other = User.objects.create_user(username="other", password="pw")

    with override_settings(MEDIA_ROOT=tmp_path):
        storage = DjangoFileStorage()
        repo = DjangoFileRepository()
        bus = get_event_bus()

        saved = UploadFileUseCase(storage=storage, repo=repo, event_bus=bus).execute(
            UploadFileCommand(
                owner_id=str(owner.pk),
                filename="notes.txt",
                content=b"microtools",
                content_type="text/plain",
            )
        )

        # Unauthenticated blocked
        assert client.get(f"/files/{saved.file_id}/url/").status_code == 401

        # IDOR: another user cannot access owner's file
        client.force_login(other)
        assert client.get(f"/files/{saved.file_id}/url/").status_code == 403

        # Owner can access
        client.force_login(owner)
        resp = client.get(f"/files/{saved.file_id}/url/")
        assert resp.status_code == 200
        assert saved.filename in resp.json()["url"]

        DeleteFileUseCase(storage=storage, repo=repo, event_bus=bus).execute(saved.file_id)
        assert client.get(f"/files/{saved.file_id}/url/").status_code == 404

        actions = list(AuditLog.objects.values_list("action", flat=True))
        assert "files.uploaded" in actions
        assert "files.deleted" in actions
