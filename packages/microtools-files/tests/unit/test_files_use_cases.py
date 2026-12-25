import pytest
from microtools_core.adapters.in_memory_event_bus import InMemoryEventBus
from microtools_core.domain.events import DomainEvent
from microtools_files.application.use_cases import (
    DeleteFileUseCase,
    GetFileUrlUseCase,
    UploadFileCommand,
    UploadFileUseCase,
)
from microtools_files.domain.entities import StoredFile


class InMemoryFileStorage:
    def __init__(self) -> None:
        self._blobs: dict[str, bytes] = {}

    def save(self, storage_key: str, content: bytes, content_type: str) -> str:
        self._blobs[storage_key] = content
        return storage_key

    def get_url(self, storage_key: str, expires_in: int = 300) -> str:
        return f"https://cdn.local/{storage_key}?exp={expires_in}"

    def delete(self, storage_key: str) -> None:
        self._blobs.pop(storage_key, None)


class InMemoryFileRepo:
    def __init__(self) -> None:
        self._files: dict[str, StoredFile] = {}

    def save(self, file: StoredFile) -> StoredFile:
        self._files[file.file_id] = file
        return file

    def get(self, file_id: str) -> StoredFile | None:
        return self._files.get(file_id)

    def delete(self, file_id: str) -> None:
        self._files.pop(file_id, None)


def test_upload_get_url_and_delete_file() -> None:
    storage = InMemoryFileStorage()
    repo = InMemoryFileRepo()
    bus = InMemoryEventBus()
    events: list[DomainEvent] = []
    bus.subscribe("*", events.append)

    saved = UploadFileUseCase(storage=storage, repo=repo, event_bus=bus).execute(
        UploadFileCommand(
            owner_id="u-1",
            filename="hello.txt",
            content=b"hello world",
            content_type="text/plain",
        )
    )
    assert saved.size_bytes == 11
    url = GetFileUrlUseCase(storage=storage, repo=repo).execute(saved.file_id)
    assert saved.storage_key in url

    DeleteFileUseCase(storage=storage, repo=repo, event_bus=bus).execute(saved.file_id)
    assert repo.get(saved.file_id) is None
    assert [e.name for e in events] == ["files.uploaded", "files.deleted"]


def test_get_missing_file_raises() -> None:
    with pytest.raises(ValueError, match="not found"):
        GetFileUrlUseCase(
            storage=InMemoryFileStorage(),
            repo=InMemoryFileRepo(),
        ).execute("missing-id")
