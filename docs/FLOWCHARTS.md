# Microtools — Flow Charts

## 1. Plugin Startup & Discovery Lifecycle
```mermaid
flowchart TD
    A["Django starts"] --> B["Load INSTALLED_APPS"]
    B --> C["microtools_core.ready()"]
    C --> D["Initialize PluginRegistry & EventBusPort"]
    D --> E["Each installed Microtool calls AppConfig.ready()"]
    E --> F["Wire concrete Adapters to Use Cases"]
    F --> G["Register PluginManifest in PluginRegistry"]
    G --> H["Subscribe Event Handlers to EventBusPort"]
    H --> I["System ready (Standalone or Coupled)"]
```

## 2. Request Flow Through Clean Architecture Layers
```mermaid
sequenceDiagram
    participant Client
    participant View as "django_app/views.py"
    participant UseCase as "application/use_cases.py"
    participant Domain as "domain/entities.py"
    participant Repo as "adapters/django_repo.py"
    participant Bus as "EventBusPort"

    Client->>View: HTTP Request
    View->>UseCase: Build Input DTO & call execute()
    UseCase->>Domain: Apply domain rules / create Entity
    UseCase->>Repo: save(entity) via Port
    Repo-->>UseCase: Persisted Entity
    UseCase->>Bus: publish(DomainEvent)
    UseCase-->>View: Output DTO
    View-->>Client: HTTP Response (JSON / HTML)
```

## 3. Event-Driven Cross-App Coupling (Example: User Registration)
```mermaid
flowchart LR
    AUTH["microtools-auth\nRegisterUserUseCase"] -->|"publish('auth.user_registered')"| BUS["Shared EventBusPort"]
    BUS --> RBAC["microtools-rbac\nAssignDefaultRole"]
    BUS --> AUDIT["microtools-audit\nRecordAuditEntry"]
    BUS --> NOTIFY["microtools-notify\nSendWelcomeEmail"]
```

## 4. Standalone Mode (Single Plugin Installed)
```mermaid
flowchart TD
    APP["Host Django Project"] --> CORE["microtools-core"]
    APP --> AUDIT["microtools-audit"]
    CORE --> BUS["InMemoryEventBus\n(0 other subscribers)"]
    AUDIT --> DB["audit_* tables\n(no cross-plugin FKs)"]
```
