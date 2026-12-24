# Microtools — Technical Requirements Document (TRD)

## 1. Repository & Packaging Strategy
- **Monorepo** using a **src-layout / workspace** pattern where every Microtool is an independent installable Python package:
  - `packages/microtools-core/`
  - `packages/microtools-audit/`
  - `packages/microtools-notify/`
  - `packages/microtools-settings/`
  - (future plugins added under `packages/microtools-<name>/`)
- **Host / Sandbox Project**: `sandbox/` — a standard Django project used to test both **standalone** and **coupled** integrations end-to-end.
- Each package has its own `pyproject.toml` so it can be installed individually (`pip install ./packages/microtools-audit`) or published independently to PyPI.

## 2. Clean Architecture Layer Rules (Mandatory per Package)
Every Microtool package follows the same internal structure:

```text
packages/microtools-<name>/
├── pyproject.toml
├── src/
│   └── microtools_<name>/
│       ├── domain/          # Entities, Value Objects, Domain Events, Domain Errors (pure Python)
│       ├── application/     # Use Cases, Input/Output DTOs, Port Protocols (pure Python)
│       ├── adapters/        # Presenters, Serializers, Repository & Gateway implementations
│       └── django_app/      # Django AppConfig, models.py, migrations, views, urls, admin, wiring
└── tests/
    ├── unit/                # Pure Python tests for domain/ and application/ (no DB, no Django)
    └── integration/         # Django ORM, HTTP, and cross-plugin event tests
```

### Dependency Constraints
- `domain/` MUST only import Python stdlib (and optionally `microtools_core.domain`).
- `application/` MUST only import `domain/` and `microtools_core.ports` / `microtools_core.events`.
- `adapters/` MAY import `application/`, `domain/`, and specific third-party libraries or Django ORM abstractions.
- `django_app/` is the **Frameworks & Drivers** layer and acts as the **Composition Root** for that plugin, wiring concrete adapters to application use cases.
- **Forbidden**: Direct imports between `microtools_a` and `microtools_b` (except both importing `microtools_core`).

## 3. Core Contracts (`microtools-core`)
1. **Plugin Manifest (`PluginManifest`)**: Declares plugin name, version, description, exported ports, published events, subscribed events, and optional URL namespace.
2. **Plugin Registry (`PluginRegistry`)**: In-memory registry populated during Django `AppConfig.ready()` to discover installed Microtools, validate versions, and inspect active event subscriptions.
3. **Event Bus Port (`EventBusPort`)**:
   - `publish(event: DomainEvent) -> None`
   - `subscribe(event_name: str, handler: Callable[[DomainEvent], None]) -> None`
   - Default implementation: `InMemoryEventBus` (synchronous, deterministic, easy to debug).
   - Future adapters: `AsyncTaskEventBus` (Celery/Dramatiq/RQ) or webhook/stream dispatcher.
4. **DTO & Result Conventions**: Immutable `@dataclass(frozen=True)` for entities/value objects/DTOs/events.

## 4. Configuration & Settings
- Each plugin reads configuration from a single namespaced dictionary in Django `settings.py`, e.g.:
  ```python
  MICROTOOLS_AUDIT = {
      "BACKEND": "microtools_audit.adapters.django_repo.DjangoAuditRepository",
      "ENABLED_EVENTS": ["*"],
  }
  ```
- Defaults are always safe for local development with zero extra configuration.

## 5. Independence vs. Coupling Requirements
- **Standalone Mode**: A plugin uses `NullEventBus` or its local `InMemoryEventBus` if no shared bus is configured. It must migrate and pass its own integration suite in isolation.
- **Coupled Mode**: When multiple Microtools are installed in a host project, `microtools_core` provides the single shared `EventBusPort` instance (and optional service locator/DI container). Each plugin registers its manifest and event handlers in `AppConfig.ready()`.

## 6. Testing & Quality Gates
- **Unit tests (`pytest`)**: Must run without `DJANGO_SETTINGS_MODULE` for `domain/` and `application/`.
- **Integration tests (`pytest-django`)**: Verify ORM repositories, migrations, views/APIs, and end-to-end event coupling in `sandbox/`.
- **Linting & Formatting**: `ruff` for lint + format.
- **Type Checking**: `mypy` (strict on `domain/` and `application/`).
- **Architecture Enforcement**: `import-linter` rules verifying inward-only dependencies and zero cross-plugin imports.
