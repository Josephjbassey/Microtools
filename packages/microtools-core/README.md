# microtools-core

The foundational contract, plugin registry, and event-bus layer for the **Microtools** Clean Architecture Django ecosystem.

All other `microtools-*` plugins depend **only** on `microtools-core`—never on each other.

## Installation
```bash
pip install microtools-core
```

## Core Components & Functions

### 1. `DomainEvent` (`microtools_core.domain.events`)
Immutable event envelope passed between plugins.
- `name: str` — dot-namespaced event name (e.g., `"auth.user_registered"`).
- `payload: dict[str, Any]` — event data.
- `event_id: str` — auto-generated UUID4.
- `occurred_at: datetime` — UTC timestamp.
- `source_plugin: str` — emitting plugin name.

```python
from microtools_core.domain.events import DomainEvent

event = DomainEvent(
    name="auth.user_registered",
    payload={"actor_id": "u-1", "email": "alice@example.com"},
    source_plugin="auth",
)
```

### 2. Event Buses (`microtools_core.adapters.*`)
All implement `EventBusPort` (`publish(event)` and `subscribe(event_name, handler)`):
- **`InMemoryEventBus`**: Synchronous, deterministic dispatch (supports `"*"` wildcard). Default in `get_event_bus()`.
- **`AsyncTaskEventBus(max_workers=4)`**: Non-blocking `ThreadPoolExecutor` dispatch with `.flush()` and `.shutdown()`.
- **`OutboxEventBus(store: OutboxStorePort)`**: Zero-Redis durable outbox; `publish()` enqueues to `OutboxStorePort`, and `drain(limit=50)` dispatches and marks `DISPATCHED`/`FAILED`.

```python
from microtools_core.runtime import get_event_bus, get_registry

bus = get_event_bus()
bus.subscribe("auth.user_registered", lambda e: print(e.payload))
bus.publish(event)
```

### 3. `PluginRegistry` & `PluginManifest`
- `get_registry().register(manifest)` — registers a plugin at startup (`AppConfig.ready()`).
- `get_registry().get(name)` — returns `PluginManifest` or raises `PluginNotFoundError`.
- `get_registry().list_all()` — lists all active plugins.

### 4. Bundled AI Agent Skill CLI
Install the Microtools AI `SKILL.md` into any project:
```bash
microtools-skill --install .gemini/skills/microtools
```
