# Microtools — Tech Stack

## 1. Core Runtime
| Layer | Choice | Rationale |
|---|---|---|
| Language | **Python 3.11+** | Modern typing (`Protocol`, `dataclass(frozen=True)`, `StrEnum`), great performance. |
| Framework | **Django 5.x** | LTS-ready, built-in ORM, migrations, admin, auth, security primitives. |
| Packaging | **uv** (workspaces) + **Hatchling** | Fast dependency resolution, monorepo workspaces, clean per-package `pyproject.toml`. |

## 2. Internal Architecture & Contracts
| Concern | Choice | Rationale |
|---|---|---|
| Domain Models & DTOs | **Stdlib `dataclasses` (`frozen=True`)** | Zero external dependencies inside `domain/` and `application/`. |
| Ports / Interfaces | **`typing.Protocol`** | Structural subtyping (duck typing with static type safety); no forced base-class inheritance. |
| Event Coupling | **In-process `InMemoryEventBus` (default)** | Zero infrastructure needed to start; swappable later via `EventBusPort`. |
| Settings | **Namespaced Django `settings` dicts** | Idiomatic Django, easy overrides in tests (`@override_settings`). |

## 3. Optional Adapter Integrations (Outer Layer Only)
| Adapter Need | Default (Zero-Infra) | Production Option(s) |
|---|---|---|
| REST API | Plain Django JSON views | Django Ninja or Django REST Framework |
| Server-rendered UI | Django Templates + HTMX | Tailwind CSS |
| Database | SQLite (dev/test) | PostgreSQL |
| Email / Notify | Console / LocMem backend | SMTP, Resend, Amazon SES |
| Background Jobs | Synchronous in-process | Celery / Dramatiq + Redis |
| File Storage | Local filesystem | S3 / Cloudflare R2 via `django-storages` |

## 4. Testing, Quality & Architecture Guardrails
| Tool | Purpose |
|---|---|
| **pytest** | Fast unit tests for `domain/` and `application/` (no Django required). |
| **pytest-django** | Integration tests for `adapters/` and `django_app/`. |
| **ruff** | Linting and code formatting. |
| **mypy** | Static type checking (strict for inner layers). |
| **import-linter** | Automated enforcement of Clean Architecture dependency rules and zero cross-plugin imports. |
