from django.core.files.base import ContentFile
from django.core.files.storage import default_storage


class DjangoFileStorage:
    def save(self, storage_key: str, content: bytes, content_type: str) -> str:
        return default_storage.save(storage_key, ContentFile(content))

    def get_url(self, storage_key: str, expires_in: int = 300) -> str:
        return default_storage.url(storage_key)

    def delete(self, storage_key: str) -> None:
        if default_storage.exists(storage_key):
            default_storage.delete(storage_key)
