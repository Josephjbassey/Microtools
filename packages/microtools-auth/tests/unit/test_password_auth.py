from datetime import datetime

import pytest
from microtools_auth.application.use_cases import (
    RequestPasswordResetUseCase,
    ResetPasswordCommand,
    ResetPasswordUseCase,
    SignInCommand,
    SignInUseCase,
    SignUpCommand,
    SignUpUseCase,
)
from microtools_auth.domain.entities import AuthUser, PasswordResetToken
from microtools_core.adapters.in_memory_event_bus import InMemoryEventBus
from microtools_core.domain.events import DomainEvent


class FakeHasher:
    def hash(self, raw_password: str) -> str:
        return f"hashed:{raw_password}"

    def verify(self, raw_password: str, password_hash: str) -> bool:
        return password_hash == f"hashed:{raw_password}"


class InMemoryUserRepo:
    def __init__(self) -> None:
        self._users: dict[str, AuthUser] = {}

    def save(self, user: AuthUser) -> AuthUser:
        self._users[user.user_id] = user
        return user

    def get_by_email(self, email: str) -> AuthUser | None:
        return next((u for u in self._users.values() if u.email == email), None)

    def get_by_id(self, user_id: str) -> AuthUser | None:
        return self._users.get(user_id)

    def update_password(self, user_id: str, password_hash: str) -> None:
        u = self._users[user_id]
        self._users[user_id] = AuthUser(
            user_id=u.user_id,
            email=u.email,
            password_hash=password_hash,
            created_at=u.created_at,
            is_active=u.is_active,
        )


class InMemoryResetRepo:
    def __init__(self) -> None:
        self._tokens: dict[str, PasswordResetToken] = {}

    def save(self, token: PasswordResetToken) -> PasswordResetToken:
        self._tokens[token.token_hash] = token
        return token

    def get_by_hash(self, token_hash: str) -> PasswordResetToken | None:
        return self._tokens.get(token_hash)

    def mark_used(self, token_id: str, used_at: datetime) -> None:
        for h, tok in self._tokens.items():
            if tok.token_id == token_id:
                self._tokens[h] = PasswordResetToken(
                    token_id=tok.token_id,
                    user_id=tok.user_id,
                    token_hash=tok.token_hash,
                    expires_at=tok.expires_at,
                    used_at=used_at,
                )


def test_signup_signin_forgot_and_reset_password() -> None:
    users = InMemoryUserRepo()
    resets = InMemoryResetRepo()
    hasher = FakeHasher()
    bus = InMemoryEventBus()
    events: list[DomainEvent] = []
    bus.subscribe("*", events.append)

    user = SignUpUseCase(users, hasher, bus).execute(
        SignUpCommand(email="Alice@Example.com", password="password123")
    )
    assert user.email == "alice@example.com"

    signed_in = SignInUseCase(users, hasher, bus).execute(
        SignInCommand(email="alice@example.com", password="password123")
    )
    assert signed_in.user_id == user.user_id

    res = RequestPasswordResetUseCase(users, resets, bus).execute("alice@example.com")
    assert res is not None
    _, raw_reset = res

    ResetPasswordUseCase(users, resets, hasher, bus).execute(
        ResetPasswordCommand(raw_token=raw_reset, new_password="newpassword99")
    )

    with pytest.raises(ValueError, match="Invalid email or password"):
        SignInUseCase(users, hasher).execute(
            SignInCommand(email="alice@example.com", password="password123")
        )
    assert SignInUseCase(users, hasher).execute(
        SignInCommand(email="alice@example.com", password="newpassword99")
    ).user_id == user.user_id

    assert [e.name for e in events] == [
        "auth.user_registered",
        "auth.login_succeeded",
        "auth.password_reset_requested",
        "auth.password_reset_completed",
    ]
