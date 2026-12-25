from microtools_files.django_app.models import StoredFileModel
from microtools_files.domain.entities import StoredFile


class DjangoFileRepository:
    @staticmethod
    def _to_entity(row: StoredFileModel) -> StoredFile:
        return StoredFile(
            file_id=row.file_id,
            owner_id=row.owner_id,
            filename=row.filename,
            content_type=row.content_type,
            size_bytes=row.size_bytes,
            storage_key=row.storage_key,
            created_at=row.created_at,
        )

    def save(self, file: StoredFile) -> StoredFile:
        row = StoredFileModel.objects.create(
            file_id=file.file_id,
            owner_id=file.owner_id,
            filename=file.filename,
            content_type=file.content_type,
            size_bytes=file.size_bytes,
            storage_key=file.storage_key,
            created_at=file.created_at,
        )
        return self._to_entity(row)

    def get(self, file_id: str) -> StoredFile | None:
        row = StoredFileModel.objects.filter(file_id=file_id).first()
        return self._to_entity(row) if row is not None else None

    def delete(self, file_id: str) -> None:
        StoredFileModel.objects.filter(file_id=file_id).delete()
