from dataclasses import dataclass
from datetime import datetime


@dataclass(frozen=True)
class StoredFile:
    file_id: str
    owner_id: str
    filename: str
    content_type: str
    size_bytes: int
    storage_key: str
    created_at: datetime

    def __post_init__(self) -> None:
        if not self.filename.strip():
            raise ValueError("filename cannot be empty.")
        if self.size_bytes < 0:
            raise ValueError("size_bytes cannot be negative.")
