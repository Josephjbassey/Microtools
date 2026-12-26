# microtools-files

File & asset management plugin with pluggable storage (`DjangoFileStorage` / S3), signed URLs, and IDOR-protected access.

## Installation & Setup
```bash
pip install microtools-files
```
```python
INSTALLED_APPS = [..., "microtools_files.django_app"]
urlpatterns = [..., path("files/", include("microtools_files.django_app.urls"))]
```

## Use Cases & Functions

### `UploadFileUseCase(storage, repo, event_bus=None)`
Saves file bytes to `FileStoragePort`, records metadata in `FileRepositoryPort`, and emits `files.uploaded`.

### `GetFileUrlUseCase(storage, repo)`
Returns a download URL for `file_id`. Pass `owner_id` to enforce ownership (raises `PermissionError` on mismatch).

### `DeleteFileUseCase(storage, repo, event_bus=None)`
Deletes blob + metadata (with optional `owner_id` check) and emits `files.deleted`.

## Security
- `GET /files/<file_id>/url/` requires login (`401`) and enforces `owner_id == request.user.pk` (`403` on IDOR attempt, unless `is_staff`).
