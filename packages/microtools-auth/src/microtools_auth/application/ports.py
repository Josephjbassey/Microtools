from datetime import datetime
from typing import Protocol

from microtools_auth.domain.entities import ApiKey, MagicLinkToken


class MagicLinkRepositoryPort(Protocol):
    def save(self, token: MagicLinkToken) -> MagicLinkToken: ...

    def get_by_hash(self, token_hash: str) -> MagicLinkToken | None: ...

    def mark_used(self, token_id: str, used_at: datetime) -> None: ...


class ApiKeyRepositoryPort(Protocol):
    def save(self, api_key: ApiKey) -> ApiKey: ...

    def get_by_hash(self, key_hash: str) -> ApiKey | None: ...

    def revoke(self, key_id: str, revoked_at: datetime) -> None: ...
