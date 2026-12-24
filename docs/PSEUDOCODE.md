# Microtools — Pseudo Code

## 1. `microtools-core`: Domain Event & Ports

```python
# microtools_core/domain/events.py
from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any
from uuid import uuid4

@dataclass(frozen=True)
class DomainEvent:
    name: str                                    # e.g. "auth.user_registered"
    payload: dict[str, Any]
    event_id: str = field(default_factory=lambda: str(uuid4()))
    occurred_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))
    source_plugin: str = ""
```

```python
# microtools_core/ports/event_bus.py
from typing import Callable, Protocol
from microtools_core.domain.events import DomainEvent

EventHandler = Callable[[DomainEvent], None]

class EventBusPort(Protocol):
    def publish(self, event: DomainEvent) -> None: ...
    def subscribe(self, event_name: str, handler: EventHandler) -> None: ...
```

```python
# microtools_core/adapters/in_memory_event_bus.py
from collections import defaultdict
from microtools_core.domain.events import DomainEvent
from microtools_core.ports.event_bus import EventHandler

class InMemoryEventBus:
    def __init__(self) -> None:
        self._handlers: dict[str, list[EventHandler]] = defaultdict(list)

    def subscribe(self, event_name: str, handler: EventHandler) -> None:
        self._handlers[event_name].append(handler)

    def publish(self, event: DomainEvent) -> None:
        # Exact match + wildcard ("*") subscribers
        for handler in self._handlers.get(event.name, []):
            handler(event)
        for handler in self._handlers.get("*", []):
            handler(event)
```

```python
# microtools_core/domain/manifest.py
from dataclasses import dataclass

@dataclass(frozen=True)
class PluginManifest:
    name: str                        # e.g. "audit"
    version: str                     # e.g. "0.1.0"
    publishes: tuple[str, ...] = ()
    subscribes: tuple[str, ...] = ()
```

---

## 2. Sample Plugin: `microtools-audit`

### Domain Layer (Pure Python)
```python
# microtools_audit/domain/entities.py
from dataclasses import dataclass
from datetime import datetime
from typing import Any

@dataclass(frozen=True)
class AuditEntry:
    entry_id: str
    action: str
    actor_id: str | None
    subject_id: str | None
    metadata: dict[str, Any]
    occurred_at: datetime
```

### Application Layer (Pure Python)
```python
# microtools_audit/application/ports.py
from typing import Protocol
from microtools_audit.domain.entities import AuditEntry

class AuditRepositoryPort(Protocol):
    def save(self, entry: AuditEntry) -> AuditEntry: ...
    def list_recent(self, limit: int = 50) -> list[AuditEntry]: ...
```

```python
# microtools_audit/application/use_cases.py
from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Any
from uuid import uuid4
from microtools_audit.domain.entities import AuditEntry
from microtools_audit.application.ports import AuditRepositoryPort

@dataclass(frozen=True)
class RecordAuditCommand:
    action: str
    actor_id: str | None = None
    subject_id: str | None = None
    metadata: dict[str, Any] | None = None

class RecordAuditUseCase:
    def __init__(self, repo: AuditRepositoryPort) -> None:
        self._repo = repo

    def execute(self, cmd: RecordAuditCommand) -> AuditEntry:
        if not cmd.action.strip():
            raise ValueError("Audit action cannot be empty")
        entry = AuditEntry(
            entry_id=str(uuid4()),
            action=cmd.action,
            actor_id=cmd.actor_id,
            subject_id=cmd.subject_id,
            metadata=cmd.metadata or {},
            occurred_at=datetime.now(timezone.utc),
        )
        return self._repo.save(entry)
```

### Adapters Layer (Translates External Events / Django ORM)
```python
# microtools_audit/adapters/event_handlers.py
from microtools_core.domain.events import DomainEvent
from microtools_audit.application.use_cases import RecordAuditCommand, RecordAuditUseCase

def make_audit_event_handler(use_case: RecordAuditUseCase):
    def handle(event: DomainEvent) -> None:
        use_case.execute(
            RecordAuditCommand(
                action=event.name,
                actor_id=event.payload.get("actor_id"),
                subject_id=event.payload.get("subject_id"),
                metadata={"source": event.source_plugin, **event.payload},
            )
        )
    return handle
```

### Django App Layer (Composition Root)
```python
# microtools_audit/django_app/apps.py
from django.apps import AppConfig
from microtools_core.runtime import get_event_bus, get_registry
from microtools_core.domain.manifest import PluginManifest
from microtools_audit.adapters.django_repo import DjangoAuditRepository
from microtools_audit.adapters.event_handlers import make_audit_event_handler
from microtools_audit.application.use_cases import RecordAuditUseCase

class MicrotoolsAuditConfig(AppConfig):
    name = "microtools_audit.django_app"
    label = "microtools_audit"

    def ready(self) -> None:
        repo = DjangoAuditRepository()
        use_case = RecordAuditUseCase(repo=repo)
        handler = make_audit_event_handler(use_case)

        get_registry().register(
            PluginManifest(name="audit", version="0.1.0", subscribes=("*",))
        )
        get_event_bus().subscribe("*", handler)
```
