# Microtools — Product Requirements Document (PRD)

## 1. Vision & Problem Statement
Django developers repeatedly rebuild the same foundational features—authentication flows, notifications, audit logs, billing/payments, file management, feature flags, webhooks, analytics, and RBAC—on every new project.

**Microtools** is a collection of modular, plugin-style Django apps where:
- **Each app works independently** out of the box inside any standard Django project (`pip install microtools-<name>` + add to `INSTALLED_APPS`).
- **Apps can be coupled together** seamlessly to assemble larger systems (e.g., Auth + RBAC + Audit + Notifications + Billing) without hard-coding cross-app dependencies.
- **Clean Architecture is enforced** across every app so core business logic stays decoupled from Django ORM, DRF, HTMX, or specific third-party providers.

## 2. Target Users
- **Solo Django Developers & Freelancers** shipping MVPs and client projects fast.
- **Startup Engineering Teams** standardizing internal building blocks across multiple services.
- **Agency Teams** composing custom web apps from a vetted library of reusable plugins.

## 3. Core Principles
1. **Plug-and-Play Independence**: Every Microtool must install, migrate, run tests, and expose a working interface with zero mandatory dependency on another Microtool (only `microtools-core` as the lightweight contract layer).
2. **Loose Coupling by Contract**: Apps communicate through shared **ports/protocols** and an **in-process event bus** (e.g., `user.created`, `payment.succeeded`), never by directly importing another plugin's ORM models.
3. **Swappable Adapters**: Every external dependency (email provider, storage backend, payment gateway, cache, queue) sits behind a port interface with a sensible default adapter (e.g., console/local/SQLite-friendly).
4. **Progressive Complexity**: Developers can start with Django templates + HTMX or JSON API (DRF/Ninja) via thin Interface Adapters without touching Domain or Application layers.
5. **Strict Clean Architecture**: Dependencies always point inward: `Frameworks & Drivers -> Interface Adapters -> Application -> Domain`.

## 4. Planned Modular Catalog (Phased)
### Phase 0: Foundation
- `microtools-core`: Plugin manifest/registry, event bus interface, base DTOs, shared domain exceptions, settings loader, and CLI scaffolding tool.

### Phase 1: Essential Building Blocks (MVP)
- `microtools-audit`: Immutable audit trail & activity logging (subscribes to events when coupled; exposes `AuditPort` when standalone).
- `microtools-notify`: Multi-channel notifications (email, in-app, webhook) with pluggable providers.
- `microtools-settings`: Dynamic runtime configuration & feature flags with caching port.

### Phase 2: Identity & Access
- `microtools-auth`: Extended auth flows (magic links, API keys, session management, email verification).
- `microtools-rbac`: Role-Based Access Control (roles, permissions, scoped policies).

### Phase 3: Commerce & Platform
- `microtools-files`: File/asset management, metadata, signed URLs, pluggable storage.
- `microtools-webhooks`: Outbound webhook delivery, signatures, retries, delivery logs.
- `microtools-billing`: Plans, subscriptions, usage metering, payment provider ports.

## 5. User Journeys
1. **Standalone Adoption**: Developer installs `microtools-audit`, adds it to `INSTALLED_APPS`, runs `migrate`, and calls the `RecordAuditEvent` use case or mounts its URLs. No other Microtool is required.
2. **Composed Project**: Developer installs `microtools-auth`, `microtools-rbac`, `microtools-audit`, and `microtools-notify`. The host project's composition root wires them to the shared event bus. When `auth` emits `auth.user_registered`, `rbac` assigns a default role, `audit` records the event, and `notify` sends a welcome message—all without any of those apps importing each other.
3. **Custom Replacement**: Developer swaps `microtools-notify`'s default Django email adapter for a Resend/SES adapter via settings or DI wiring, with zero changes to business logic.

## 6. Success Criteria
- Adding a standalone Microtool to a fresh Django project takes **< 5 minutes**.
- Domain & Application unit tests run in **< 1 second** with zero database/Django setup required.
- Zero circular or hard cross-plugin imports across the repository (enforced by import checks).
- Every plugin ships with a clear README, contract specification, example wiring, and test suite.

## 7. Non-Goals (For Initial Releases)
- Building a monolithic SaaS starter kit that forces a single frontend framework.
- Replacing Django's built-in admin, ORM, or core `django.contrib.auth`.
- Distributed microservices orchestration (initial coupling is strictly in-process, with an adapter seam to swap in Celery/Redis later).

## 8. Collaboration Model
- **Owner (You)**: Implements modules step by step.
- **Supervisor (Assistant)**: Reviews architecture boundaries, verifies Clean Architecture compliance, validates contracts/tests, and guides each phase.
