from typing import Any

from microtools_core.domain.events import DomainEvent
from microtools_core.ports.event_bus import EventHandler

from microtools_audit.application.use_cases import (
    RecordAuditCommand,
    RecordAuditUseCase,
)

_SENSITIVE_KEYS = frozenset(
    {"raw_token", "token", "code", "secret", "password", "password_hash", "api_key"}
)


def _redact_payload(data: dict[str, Any]) -> dict[str, Any]:
    sanitized: dict[str, Any] = {}
    for key, value in data.items():
        if key.lower() in _SENSITIVE_KEYS:
            sanitized[key] = "[REDACTED]"
        elif isinstance(value, dict):
            sanitized[key] = _redact_payload(value)
        else:
            sanitized[key] = value
    return sanitized


def make_audit_event_handler(use_case: RecordAuditUseCase) -> EventHandler:
    def handle(event: DomainEvent) -> None:
        safe_payload = _redact_payload(event.payload)
        use_case.execute(
            RecordAuditCommand(
                action=event.name,
                actor_id=safe_payload.get("actor_id"),
                subject_id=safe_payload.get("subject_id"),
                metadata={"source_plugin": event.source_plugin, **safe_payload},
            )
        )

    return handle
