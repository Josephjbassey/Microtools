# Microtools — Architecture Document

## 1. Clean Architecture Layering (Inside Every Microtool)
Every Microtool enforces the **Dependency Rule**: source code dependencies point strictly inward.

```mermaid
flowchart TD
    subgraph Outer["Frameworks & Drivers (django_app/)"]
        D1["Django Views / URLs / Admin"]
        D2["Django ORM Models & Migrations"]
        D3["AppConfig (Composition Root)"]
    end

    subgraph Adapters["Interface Adapters (adapters/)"]
        A1["Presenters & Serializers"]
        A2["DjangoRepository / EmailGateway"]
        A3["Event Handlers (Subscribers)"]
    end

    subgraph App["Application Layer (application/)"]
        U1["Use Cases / Interactors"]
        U2["Input / Output DTOs"]
        U3["Port Protocols (Repository, EventBus)"]
    end

    subgraph Domain["Domain Layer (domain/)"]
        E1["Entities & Value Objects"]
        E2["Domain Events"]
        E3["Domain Rules & Exceptions"]
    end

    D1 --> A1
    D2 --> A2
    D3 --> A2
    D3 --> A3
    A1 --> U2
    A2 -. implements .-> U3
    A3 --> U1
    U1 --> U3
    U1 --> E1
    U1 --> E2
    E1 --> E3
```

## 2. Independent vs. Coupled Architecture
All plugins depend **only** on `microtools-core`—never on each other.

```mermaid
flowchart LR
    subgraph Host["Host Django Project (Composition Root)"]
        BUS["Shared EventBusPort\n(InMemoryEventBus)"]
        REG["PluginRegistry"]
    end

    AUTH["microtools-auth"]
    RBAC["microtools-rbac"]
    AUDIT["microtools-audit"]
    NOTIFY["microtools-notify"]
    CORE["microtools-core"]

    AUTH --> CORE
    RBAC --> CORE
    AUDIT --> CORE
    NOTIFY --> CORE

    AUTH -- "publish: auth.user_registered" --> BUS
    BUS -- "dispatch" --> RBAC
    BUS -- "dispatch" --> AUDIT
    BUS -- "dispatch" --> NOTIFY

    AUTH -. "register manifest" .-> REG
    RBAC -. "register manifest" .-> REG
    AUDIT -. "register manifest" .-> REG
    NOTIFY -. "register manifest" .-> REG
```

### How Independence Works
- Installing **only** `microtools-audit` + `microtools-core` works immediately.
- Calling `audit` use cases or hitting `audit` URLs works even if no other Microtool is installed.
- If a plugin is uninstalled, remaining plugins keep running without `ImportError`.

### How Coupling Works
1. **Event-Driven Coupling (Preferred)**:
   - Producer emits a `DomainEvent` (e.g., `DomainEvent(name="auth.user_registered", payload={"user_id": "123", "email": "a@b.com"})`) via `EventBusPort`.
   - Any installed consumer subscribed to `"auth.user_registered"` (or `"*"` for `audit`) reacts independently.
2. **Port-Based Coupling (When a Return Value is Needed)**:
   - A plugin defines a `Protocol` port in `microtools-core` (or its own `application/ports.py`).
   - The host project injects the concrete adapter from another Microtool (or a custom implementation) during app wiring.

## 3. Monorepo Layout
```text
Microtools/
├── pyproject.toml                  # uv workspace root + ruff/mypy/import-linter config
├── docs/
│   ├── PRD.md
│   ├── TRD.md
│   ├── TECH_STACK.md
│   ├── ARCHITECTURE.md
│   ├── PSEUDOCODE.md
│   └── FLOWCHARTS.md
├── packages/
│   ├── microtools-core/
│   ├── microtools-audit/
│   ├── microtools-notify/
│   └── microtools-settings/
└── sandbox/                        # Host Django project for standalone & coupled testing
    ├── manage.py
    └── sandbox/
        ├── settings.py
        └── urls.py
```

## 4. Key Architectural Decisions (ADRs)
- **ADR-001 (In-Process Event Bus First)**: Avoids requiring Redis/Celery to run or test Microtools. The `EventBusPort` abstraction makes async backends a drop-in adapter later.
- **ADR-002 (No Cross-Plugin Foreign Keys)**: Plugins reference external entities by opaque string/UUID IDs (`actor_id: str`, `subject_id: str`) rather than `models.ForeignKey` to another plugin's tables. This preserves standalone migrations and allows swapping auth/user models.
- **ADR-003 (Per-Plugin Composition Root)**: Each plugin's `django_app/wiring.py` assembles its default adapters and use cases, keeping `views.py` and `signals.py` thin.
