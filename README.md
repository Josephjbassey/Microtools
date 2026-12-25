# Microtools

Modular, Clean Architecture Django plugins that work **independently** out of the box and **couple cleanly** through `microtools-core` contracts and domain events.

## Packages
| Package | Purpose |
|---|---|
| `microtools-core` | `DomainEvent`, `EventBusPort` (`InMemoryEventBus`, `AsyncTaskEventBus`), `PluginManifest`, `PluginRegistry` |
| `microtools-audit` | Immutable audit trail (`*` event subscriber) |
| `microtools-notify` | Multi-channel notifications (`auth.user_registered` subscriber) |
| `microtools-settings` | Dynamic runtime settings & feature flags |
| `microtools-auth` | Magic links & API keys |
| `microtools-rbac` | Scoped roles & permissions |
| `microtools-files` | File metadata, signed URLs & pluggable storage |
| `microtools-webhooks` | Outbound webhook delivery & HMAC-SHA256 signing |
| `microtools-billing` | Plans, subscriptions & payment gateway ports |
| `microtools-orgs` | Organizations, memberships & invitations |

## Architecture Rules
Every plugin follows strict Clean Architecture:
- `domain/` — pure Python entities, value objects, domain events (no Django imports)
- `application/` — use cases, DTOs, `Protocol` ports (no Django/adapter imports)
- `adapters/` — Django ORM repositories, email/HTTP/storage gateways, event handlers
- `django_app/` — `AppConfig`, models, migrations, admin, views, URLs

## Development & Quality Gates
```bash
uv sync
uv run pytest -v
uv run ruff check packages/
uv run lint-imports
```

## Scaffold a New Plugin
```bash
uv run python scripts/new_plugin.py analytics
```
