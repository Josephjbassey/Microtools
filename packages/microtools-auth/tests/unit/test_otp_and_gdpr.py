from datetime import datetime

import pytest

from microtools_auth.application.use_cases import (
    CreateOtpUseCase,
    DeleteAccountGdprUseCase,
    RecordLoginSessionUseCase,
    VerifyOtpUseCase,
)
from microtools_auth.domain.entities import LoginSession, OtpCode
from microtools_core.adapters.in_memory_event_bus import InMemoryEventBus
from microtools_core.domain.events import DomainEvent


class InMemoryOtpRepo:
    def __init__(self) -> None:
        self._items: list[OtpCode] = []

    def save(self, otp: OtpCode) -> OtpCode:
        self._items.append(otp)
        return otp

    def get_latest_by_subject(self, subject_id: str, purpose: str) -> OtpCode | None:
        matches = [
            o for o in self._items if o.subject_id == subject_id and o.purpose == purpose
        ]
        return matches[-1] if matches else None

    def mark_used(self, code_id: str, used_at: datetime) -> None:
        for i, o in enumerate(self._items):
            if o.code_id == code_id:
                self._items[i] = OtpCode(
                    code_id=o.code_id,
                    subject_id=o.subject_id,
                    code_hash=o.code_hash,
                    purpose=o.purpose,
                    expires_at=o.expires_at,
                    used_at=used_at,
                )


class InMemorySessionRepo:
    def __init__(self) -> None:
        self._sessions: list[LoginSession] = []

    def save(self, session: LoginSession) -> LoginSession:
        self._sessions.append(session)
        return session

    def list_for_subject(self, subject_id: str) -> list[LoginSession]:
        return [s for s in self._sessions if s.subject_id == subject_id]

    def delete_for_subject(self, subject_id: str) -> int:
        before = len(self._sessions)
        self._sessions = [s for s in self._sessions if s.subject_id != subject_id]
        return before - len(self._sessions)


def test_otp_create_and_verify() -> None:
    repo = InMemoryOtpRepo()
    bus = InMemoryEventBus()
    events: list[DomainEvent] = []
    bus.subscribe("*", events.append)

    _, code = CreateOtpUseCase(repo=repo, event_bus=bus).execute("u-1", purpose="mfa")
    assert len(code) == 6

    verified = VerifyOtpUseCase(repo=repo, event_bus=bus).execute("u-1", code, purpose="mfa")
    assert verified.is_used()
    assert [e.name for e in events] == ["auth.otp_requested", "auth.otp_verified"]

    with pytest.raises(ValueError, match="already been used"):
        VerifyOtpUseCase(repo=repo).execute("u-1", code, purpose="mfa")


def test_session_ip_tracking_and_gdpr_deletion() -> None:
    sessions = InMemorySessionRepo()
    bus = InMemoryEventBus()
    events: list[DomainEvent] = []
    bus.subscribe("*", events.append)

    RecordLoginSessionUseCase(repo=sessions, event_bus=bus).execute(
        "u-1", ip_address="192.168.1.10", user_agent="Mozilla/5.0"
    )
    assert len(sessions.list_for_subject("u-1")) == 1

    deleted = DeleteAccountGdprUseCase(session_repo=sessions, event_bus=bus).execute("u-1")
    assert deleted == 1
    assert sessions.list_for_subject("u-1") == []
    assert [e.name for e in events] == ["auth.session_recorded", "auth.user_deleted"]
