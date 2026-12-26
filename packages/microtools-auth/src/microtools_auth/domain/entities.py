from dataclasses import dataclass
from datetime import datetime


@dataclass(frozen=True)
class MagicLinkToken:
    token_id: str
    email: str
    token_hash: str
    expires_at: datetime
    used_at: datetime | None = None

    def __post_init__(self) -> None:
        if not self.email.strip():
            raise ValueError("Email cannot be empty.")

    def is_expired(self, now: datetime) -> bool:
        return now >= self.expires_at

    def is_used(self) -> bool:
        return self.used_at is not None


@dataclass(frozen=True)
class ApiKey:
    key_id: str
    owner_id: str
    name: str
    key_prefix: str
    key_hash: str
    created_at: datetime
    revoked_at: datetime | None = None

    def __post_init__(self) -> None:
        if not self.owner_id.strip():
            raise ValueError("API key owner_id cannot be empty.")
        if not self.name.strip():
            raise ValueError("API key name cannot be empty.")

    def is_revoked(self) -> bool:
        return self.revoked_at is not None


@dataclass(frozen=True)
class OtpCode:
    code_id: str
    subject_id: str
    code_hash: str
    purpose: str
    expires_at: datetime
    used_at: datetime | None = None

    def is_expired(self, now: datetime) -> bool:
        return now >= self.expires_at

    def is_used(self) -> bool:
        return self.used_at is not None


@dataclass(frozen=True)
class LoginSession:
    session_id: str
    subject_id: str
    ip_address: str
    user_agent: str
    created_at: datetime


@dataclass(frozen=True)
class ImpersonationSession:
    impersonator_id: str
    target_id: str
    read_only: bool
    started_at: datetime

    def __post_init__(self) -> None:
        if not self.impersonator_id.strip() or not self.target_id.strip():
            raise ValueError("impersonator_id and target_id cannot be empty.")
        if self.impersonator_id == self.target_id:
            raise ValueError("Cannot impersonate yourself.")


@dataclass(frozen=True)
class AuthUser:
    user_id: str
    email: str
    password_hash: str
    created_at: datetime
    is_active: bool = True

    def __post_init__(self) -> None:
        if not self.email.strip() or "@" not in self.email:
            raise ValueError("Valid email is required.")


@dataclass(frozen=True)
class PasswordResetToken:
    token_id: str
    user_id: str
    token_hash: str
    expires_at: datetime
    used_at: datetime | None = None

    def is_expired(self, now: datetime) -> bool:
        return now >= self.expires_at

    def is_used(self) -> bool:
        return self.used_at is not None
