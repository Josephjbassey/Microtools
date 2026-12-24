from datetime import UTC, datetime, timedelta

import pytest

from microtools_auth.application.use_cases import (
    CreateApiKeyCommand,
    CreateApiKeyUseCase,
    CreateMagicLinkCommand,
    CreateMagicLinkUseCase,
    VerifyApiKeyUseCase,
    VerifyMagicLinkUseCase,
)
from microtools_auth.domain.entities import ApiKey, MagicLinkToken
from microtools_core.adapters.in_memory_event_bus import InMemoryEventBus
from microtools_core.domain.events import DomainEvent


class InMemoryMagicLinkRepo:
    def __init__(self) -> None:
        self._by_hash: dict[str, MagicLinkToken] = {}

    def save(self, token: MagicLinkToken) -> MagicLinkToken:
        self._by_hash[token.token_hash] = token
        return token

    def get_by_hash(self, token_hash: str) -> MagicLinkToken | None:
        return self._by_hash.get(token_hash)

    def mark_used(self, token_id: str, used_at: datetime) -> None:
        for h, tok in self._by_hash.items():
            if tok.token_id == token_id:
                self._by_hash[h] = MagicLinkToken(
                    token_id=tok.token_id,
                    email=tok.email,
                    token_hash=tok.token_hash,
                    expires_at=tok.expires_at,
                    used_at=used_at,
                )
                return


class InMemoryApiKeyRepo:
    def __init__(self) -> None:
        self._by_hash: dict[str, ApiKey] = {}

    def save(self, api_key: ApiKey) -> ApiKey:
        self._by_hash[api_key.key_hash] = api_key
        return api_key

    def get_by_hash(self, key_hash: str) -> ApiKey | None:
        return self._by_hash.get(key_hash)

    def revoke(self, key_id: str, revoked_at: datetime) -> None:
        for h, key in self._by_hash.items():
            if key.key_id == key_id:
                self._by_hash[h] = ApiKey(
                    key_id=key.key_id,
                    owner_id=key.owner_id,
                    name=key.name,
                    key_prefix=key.key_prefix,
                    key_hash=key.key_hash,
                    created_at=key.created_at,
                    revoked_at=revoked_at,
                )
                return


def test_create_and_verify_magic_link_emits_events() -> None:
    repo = InMemoryMagicLinkRepo()
    bus = InMemoryEventBus()
    events: list[DomainEvent] = []
    bus.subscribe("*", events.append)

    token, raw = CreateMagicLinkUseCase(repo=repo, event_bus=bus).execute(
        CreateMagicLinkCommand(email="alice@example.com")
    )
    verified = VerifyMagicLinkUseCase(repo=repo, event_bus=bus).execute(raw)

    assert verified.token_id == token.token_id
    assert verified.is_used()
    assert [e.name for e in events] == [
        "auth.magic_link_requested",
        "auth.login_succeeded",
    ]


def test_magic_link_cannot_be_reused_or_expired() -> None:
    repo = InMemoryMagicLinkRepo()
    _, raw = CreateMagicLinkUseCase(repo=repo).execute(
        CreateMagicLinkCommand(email="bob@example.com")
    )
    verifier = VerifyMagicLinkUseCase(repo=repo)
    verifier.execute(raw)

    with pytest.raises(ValueError, match="already been used"):
        verifier.execute(raw)

    expired = MagicLinkToken(
        token_id="t-exp",
        email="exp@example.com",
        token_hash=repo._by_hash[next(iter(repo._by_hash))].token_hash,
        expires_at=datetime.now(UTC) - timedelta(minutes=1),
    )
    repo.save(expired)
    with pytest.raises(ValueError, match="expired"):
        verifier.execute(raw)


def test_create_verify_and_revoke_api_key() -> None:
    repo = InMemoryApiKeyRepo()
    bus = InMemoryEventBus()
    events: list[DomainEvent] = []
    bus.subscribe("auth.api_key_created", events.append)

    created, raw_key = CreateApiKeyUseCase(repo=repo, event_bus=bus).execute(
        CreateApiKeyCommand(owner_id="u-1", name="CI Key")
    )
    assert raw_key.startswith("mt_")
    assert len(events) == 1

    verified = VerifyApiKeyUseCase(repo=repo).execute(raw_key)
    assert verified.key_id == created.key_id

    repo.revoke(created.key_id, datetime.now(UTC))
    with pytest.raises(ValueError, match="revoked"):
        VerifyApiKeyUseCase(repo=repo).execute(raw_key)
