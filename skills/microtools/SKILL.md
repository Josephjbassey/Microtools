---
name: microtools
description: Guide for building, using, and extending Microtools — modular Clean Architecture Django plugins that work standalone or coupled via microtools-core.
---

# Microtools — AI Agent Skill

## Core Architecture Rules (Mandatory)
1. **Dependency Rule**: Dependencies point strictly inward:
   `django_app/ | adapters/ -> application/ -> domain/`
   - `domain/` must ONLY import Python stdlib (zero Django imports).
   - `application/` must ONLY import `domain/` and `microtools_core` (`DomainEvent`, `EventBusPort`).
2. **Plugin Independence**:
   - NEVER import directly from another `microtools_*` plugin (only `microtools_core` is shared).
   - NEVER use `models.ForeignKey` across plugins—reference external entities by opaque string/UUID IDs (`actor_id`, `owner_id`, `subject_id`).
3. **Coupling via Events**:
   - Plugins publish `DomainEvent`s to `microtools_core.runtime.get_event_bus()`.
   - Subscribers react in `AppConfig.ready()` via `adapters/event_handlers.py`.

## Available Plugins
| Package | Django App | Key Use Cases |
|---|---|---|
| `microtools-core` | *(pure Python)* | `get_event_bus()`, `get_registry()`, `InMemoryEventBus`, `AsyncTaskEventBus` |
| `microtools-audit` | `microtools_audit.django_app` | `RecordAuditUseCase`, `ListRecentAuditsUseCase` |
| `microtools-notify` | `microtools_notify.django_app` | `SendNotificationUseCase`, `ListNotificationsUseCase` |
| `microtools-settings` | `microtools_settings.django_app` | `SetSettingUseCase`, `GetSettingUseCase`, `IsFeatureEnabledUseCase` |
| `microtools-auth` | `microtools_auth.django_app` | `CreateMagicLinkUseCase`, `VerifyMagicLinkUseCase`, `CreateApiKeyUseCase`, `VerifyApiKeyUseCase` |
| `microtools-rbac` | `microtools_rbac.django_app` | `AssignRoleUseCase`, `CheckPermissionUseCase`, `ensure_role` |
| `microtools-files` | `microtools_files.django_app` | `UploadFileUseCase`, `GetFileUrlUseCase`, `DeleteFileUseCase` |
| `microtools-webhooks` | `microtools_webhooks.django_app` | `DispatchWebhookUseCase`, `sign_payload` |
| `microtools-billing` | `microtools_billing.django_app` | `SubscribeUseCase`, `CancelSubscriptionUseCase` |
| `microtools-orgs` | `microtools_orgs.django_app` | `CreateOrgUseCase`, `InviteMemberUseCase`, `AcceptInvitationUseCase` |

## Adding a New Plugin
1. Scaffold: `uv run python scripts/new_plugin.py <name>`
2. Register in root `pyproject.toml` (`dependencies`, `[tool.uv.sources]`, and `[tool.importlinter]` contracts) and run `uv sync`.
3. Implement `domain/` -> `application/` -> unit tests -> `adapters/` -> `django_app/` -> integration tests.
4. Generate migrations: `uv run python sandbox/manage.py makemigrations microtools_<name>`.

## Verification Gates (Run Before Finishing)
```bash
uv run pytest -v
uv run ruff check packages/
uv run lint-imports
```
