from dataclasses import dataclass
from datetime import UTC, datetime
from uuid import uuid4

from microtools_core.domain.events import DomainEvent
from microtools_core.ports.event_bus import EventBusPort

from microtools_files.application.ports import FileRepositoryPort, FileStoragePort
from microtools_files.domain.entities import StoredFile


@dataclass(frozen=True)
class UploadFileCommand:
    owner_id: str
    filename: str
    content: bytes
    content_type: str = "application/octet-stream"


class UploadFileUseCase:
    def __init__(
        self,
        storage: FileStoragePort,
        repo: FileRepositoryPort,
        event_bus: EventBusPort | None = None,
    ) -> None:
        self._storage = storage
        self._repo = repo
        self._event_bus = event_bus

    def execute(self, cmd: UploadFileCommand) -> StoredFile:
        file_id = str(uuid4())
        storage_key = f"{cmd.owner_id}/{file_id}_{cmd.filename}"
        saved_key = self._storage.save(storage_key, cmd.content, cmd.content_type)
        entity = StoredFile(
            file_id=file_id,
            owner_id=cmd.owner_id,
            filename=cmd.filename,
            content_type=cmd.content_type,
            size_bytes=len(cmd.content),
            storage_key=saved_key,
            created_at=datetime.now(UTC),
        )
        saved = self._repo.save(entity)
        if self._event_bus is not None:
            self._event_bus.publish(
                DomainEvent(
                    name="files.uploaded",
                    payload={
                        "file_id": saved.file_id,
                        "owner_id": saved.owner_id,
                        "filename": saved.filename,
                        "size_bytes": saved.size_bytes,
                    },
                    source_plugin="files",
                )
            )
        return saved


class GetFileUrlUseCase:
    def __init__(self, storage: FileStoragePort, repo: FileRepositoryPort) -> None:
        self._storage = storage
        self._repo = repo

    def execute(
        self,
        file_id: str,
        expires_in: int = 300,
        owner_id: str | None = None,
    ) -> str:
        entity = self._repo.get(file_id)
        if entity is None:
            raise ValueError(f"File '{file_id}' not found.")
        if owner_id is not None and entity.owner_id != owner_id:
            raise PermissionError("You do not have permission to access this file.")
        return self._storage.get_url(entity.storage_key, expires_in=expires_in)


class DeleteFileUseCase:
    def __init__(
        self,
        storage: FileStoragePort,
        repo: FileRepositoryPort,
        event_bus: EventBusPort | None = None,
    ) -> None:
        self._storage = storage
        self._repo = repo
        self._event_bus = event_bus

    def execute(self, file_id: str, owner_id: str | None = None) -> None:
        entity = self._repo.get(file_id)
        if entity is None:
            raise ValueError(f"File '{file_id}' not found.")
        if owner_id is not None and entity.owner_id != owner_id:
            raise PermissionError("You do not have permission to delete this file.")
        self._storage.delete(entity.storage_key)
        self._repo.delete(file_id)
        if self._event_bus is not None:
            self._event_bus.publish(
                DomainEvent(
                    name="files.deleted",
                    payload={"file_id": file_id, "owner_id": entity.owner_id},
                    source_plugin="files",
                )
            )
