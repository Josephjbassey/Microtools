from microtools_core.domain.events import DomainEvent
from microtools_core.ports.event_bus import EventHandler

from microtools_audit.application.use_cases import (
    RecordAuditCommand,
    RecordAuditUseCase,
)


def make_audit_event_handler(use_case: RecordAuditUseCase) -> EventHandler:
    def handle(event: DomainEvent) -> None:
        use_case.execute(
            RecordAuditCommand(
                action=event.name,
                actor_id=event.payload.get("actor_id"),
                subject_id=event.payload.get("subject_id"),
                metadata={"source_plugin": event.source_plugin, **event.payload},
            )
        )

    return handle