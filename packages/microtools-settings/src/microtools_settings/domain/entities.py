from dataclasses import dataclass
from datetime import datetime
from typing import Any


@dataclass(frozen=True)
class SettingEntry:
    key: str
    value: Any
    updated_at: datetime
    description: str = ""

    def __post_init__(self) -> None:
        if not self.key.strip():
            raise ValueError("Setting key cannot be empty.")
