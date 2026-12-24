import hashlib
import secrets
from dataclasses import dataclass
from datetime import UTC, datetime, timedelta
from uuid import uuid4

from microtools_core.domain.events import DomainEvent
from microtools_core.ports.event_bus import EventBusPort

from microtools_auth.application.ports import (
    ApiKeyRepositoryPort,
    MagicLinkRepositoryPort,
)
from microtools_auth.domain.entities import ApiKey, MagicLinkToken


def _sha256(raw: str) -> str:
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()


@dataclass(frozen=True)
class CreateMagicLinkCommand:
    email: str
    ttl_minutes: int = 15


class CreateMagicLinkUseCase:
    def __init__(
        self,
        repo: MagicLinkRepositoryPort,
        event_bus: EventBusPort | None = None,
    ) -> None:
        self._repo = repo
        self._event_bus = event_bus

    def execute(self, cmd: CreateMagicLinkCommand) -> tuple[MagicLinkToken, str]:
        if cmd.ttl_minutes <= 0:
            raise ValueError("ttl_minutes must be positive.")
        raw_token = secrets.token_urlsafe(32)
        now = datetime.now(UTC)
        token = MagicLinkToken(
            token_id=str(uuid4()),
            email=cmd.email.strip(),
            token_hash=_sha256(raw_token),
            expires_at=now + timedelta(minutes=cmd.ttl_minutes),
        )
        saved = self._repo.save(token)
        if self._event_bus is not None:
            self._event_bus.publish(
                DomainEvent(
                    name="auth.magic_link_requested",
                    payload={"email": saved.email, "raw_token": raw_token},
                    source_plugin="auth",
                )
            )
        return saved, raw_token


class VerifyMagicLinkUseCase:
    def __init__(
        self,
        repo: MagicLinkRepositoryPort,
        event_bus: EventBusPort | None = None,
    ) -> None:
        self._repo = repo
        self._event_bus = event_bus

    def execute(self, raw_token: str) -> MagicLinkToken:
        token = self._repo.get_by_hash(_sha256(raw_token))
        if token is None:
            raise ValueError("Invalid magic link token.")
        if token.is_used():
            raise ValueError("Magic link token has already been used.")
        now = datetime.now(UTC)
        if token.is_expired(now):
            raise ValueError("Magic link token has expired.")

        self._repo.mark_used(token.token_id, now)
        if self._event_bus is not None:
            self._event_bus.publish(
                DomainEvent(
                    name="auth.login_succeeded",
                    payload={"email": token.email, "method": "magic_link"},
                    source_plugin="auth",
                )
            )
        return MagicLinkToken(
            token_id=token.token_id,
            email=token.email,
            token_hash=token.token_hash,
            expires_at=token.expires_at,
            used_at=now,
        )


@dataclass(frozen=True)
class CreateApiKeyCommand:
    owner_id: str
    name: str


class CreateApiKeyUseCase:
    def __init__(
        self,
        repo: ApiKeyRepositoryPort,
        event_bus: EventBusPort | None = None,
    ) -> None:
        self._repo = repo
        self._event_bus = event_bus

    def execute(self, cmd: CreateApiKeyCommand) -> tuple[ApiKey, str]:
        raw_key = f"mt_{secrets.token_urlsafe(24)}"
        now = datetime.now(UTC)
        api_key = ApiKey(
            key_id=str(uuid4()),
            owner_id=cmd.owner_id,
            name=cmd.name,
            key_prefix=raw_key[:8],
            key_hash=_sha256(raw_key),
            created_at=now,
        )
        saved = self._repo.save(api_key)
        if self._event_bus is not None:
            self._event_bus.publish(
                DomainEvent(
                    name="auth.api_key_created",
                    payload={
                        "key_id": saved.key_id,
                        "owner_id": saved.owner_id,
                        "key_prefix": saved.key_prefix,
                    },
                    source_plugin="auth",
                )
            )
        return saved, raw_key


class VerifyApiKeyUseCase:
    def __init__(self, repo: ApiKeyRepositoryPort) -> None:
        self._repo = repo

    def execute(self, raw_key: str) -> ApiKey:
        api_key = self._repo.get_by_hash(_sha256(raw_key))
        if api_key is None:
            raise ValueError("Invalid API key.")
        if api_key.is_revoked():
            raise ValueError("API key has been revoked.")
        return api_key
