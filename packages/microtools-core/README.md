# Microtools — Modular Clean Architecture Django Suite

> **One install. Twelve independent, production-ready Django modules.**  
> Use any module **on its own**, or enable several together and let them **communicate automatically** through a shared event bus—without messy imports, cross-app foreign keys, or vendor lock-in.

---

## Package Directory (Click to Jump)

| # | Module | What It Solves | Jump To |
|---|---|---|---|
| 0 | **Overview & Architecture** | How Microtools works, Clean Architecture layers, & flows | [Read Overview](#how-microtools-works-for-everyone) |
| 1 | **`microtools-core`** | Event Bus (`InMemory`, `Async`, `Outbox`), Registry, AI Skill CLI | [View `core`](#1-microtools-core) |
| 2 | **`microtools-auth`** | Magic Links, API Keys, 6-Digit OTP, IP Tracking, Impersonation, GDPR | [View `auth`](#2-microtools-auth) |
| 3 | **`microtools-orgs`** | Multi-Tenant Workspaces, Invites, Fail-Closed Query Guard | [View `orgs`](#3-microtools-orgs) |
| 4 | **`microtools-rbac`** | Scoped Roles & Permissions (`owner`, `admin`, `member`, custom) | [View `rbac`](#4-microtools-rbac) |
| 5 | **`microtools-billing`** | Plans, Subscriptions, Stripe/Paystack/Flutterwave, Credit Ledger | [View `billing`](#5-microtools-billing) |
| 6 | **`microtools-notify`** | Email & In-App Notifications + Built-In Templates (No 3rd-Party Required) | [View `notify`](#6-microtools-notify) |
| 7 | **`microtools-audit`** | Immutable Activity & Compliance Log (`*` Event Listener) | [View `audit`](#7-microtools-audit) |
| 8 | **`microtools-files`** | File Uploads, Signed URLs, IDOR-Protected Downloads | [View `files`](#8-microtools-files) |
| 9 | **`microtools-webhooks`** | Outbound HMAC-Signed Webhooks + Inbound Idempotency | [View `webhooks`](#9-microtools-webhooks) |
| 10 | **`microtools-settings`** | Runtime Feature Flags & Dynamic App Settings | [View `settings`](#10-microtools-settings) |
| 11 | **`microtools-ratelimit`** | Contextual Abuse & Spam Protection (User / Org / IP) | [View `ratelimit`](#11-microtools-ratelimit) |
| 12 | **`microtools-ai`** | Swappable OpenAI / Anthropic / Gemini + Automatic Fallback + Metering | [View `ai`](#12-microtools-ai) |

---

## How Microtools Works (For Everyone)

### Plain-English Mental Model
Imagine building a house with **pre-wired smart appliances** instead of soldering wires from scratch:
- **Each Microtool** (`auth`, `billing`, `notify`, `audit`, etc.) is a self-contained appliance.
- **`microtools-core`** is the **power & message strip** in the wall.
- When `auth` finishes signing up a user, it shouts `"auth.user_registered"` onto the bus.
- `rbac` hears it and gives the user a `"member"` role; `notify` hears it and sends a welcome email; `audit` hears it and writes a compliance log.
- If you uninstall `notify`, nothing crashes—`auth` and `audit` keep working normally.

### Architecture Flow (Clean Architecture Layers)
Every module separates **business rules** from **Django/database details** so your core logic is fast to test and easy to swap:

```text
  HTTP Request / Django View  (django_app/views.py)
               |
               v
       Interface Adapter       (adapters/django_repo.py, email, gateways)
               |
               v
     Application Use Case      (application/use_cases.py  <-- Pure Python)
               |
               +---> Domain Entity / Rules   (domain/entities.py <-- Pure Python)
               |
               +---> EventBusPort.publish()  -->  Other Subscribed Microtools
```

### End-to-End SaaS User Flow (Example: New Customer Onboarding)
```text
  [1. User submits email]
           |
           v
  [2. microtools-ratelimit] ---> Too many tries? ---> [Block 429]
           | (Allowed)
           v
  [3. microtools-auth]      ---> Creates Magic Link / OTP + logs IP
           | (Verified -> emits "auth.login_succeeded")
           v
  [4. microtools-orgs]      ---> Creates Workspace + adds Owner
           | (emits "orgs.created")
           v
  [5. microtools-rbac]      ---> Grants "owner" permissions for that Org
           |
           v
  [6. microtools-billing]   ---> Charges Stripe/Paystack + grants Credits
           | (emits "billing.subscription_created")
           v
  [7. microtools-notify]    ---> Emails Welcome Template (SMTP / Console)
  [8. microtools-audit]     ---> Records every step in AuditLog automatically
  [9. microtools-webhooks]  ---> Signs & sends event to external CRM
```

### Quick Installation & Setup
```bash
pip install microtools-core
```
Add only the modules you want to `settings.py`:
```python
INSTALLED_APPS = [
    # Django built-ins...
    "microtools_audit.django_app",
    "microtools_notify.django_app",
    "microtools_settings.django_app",
    "microtools_auth.django_app",
    "microtools_rbac.django_app",
    "microtools_files.django_app",
    "microtools_webhooks.django_app",
    "microtools_billing.django_app",
    "microtools_orgs.django_app",
    "microtools_ratelimit.django_app",
    "microtools_ai.django_app",
]
```
Run `python manage.py migrate`.

---

## 1. `microtools-core`
**The shared backbone: Event Bus, Plugin Registry, and Bundled AI Skill.**

- **Logic Flow:**
  1. `AppConfig.ready()` registers each installed plugin's `PluginManifest` in `PluginRegistry`.
  2. Producers call `get_event_bus().publish(DomainEvent(...))`.
  3. Consumers subscribe to exact names (`"billing.subscription_created"`) or `"*"` (everything).
- **Three Built-In Event Buses:**
  - `InMemoryEventBus` — instant, synchronous (default).
  - `AsyncTaskEventBus` — background `ThreadPoolExecutor` (non-blocking HTTP requests).
  - `OutboxEventBus` — durable queue with `.drain()` and failure tracking (zero Redis required).

<details>
<summary><strong>Pseudocode &amp; Implementation Example (core)</strong></summary>

```text
PSEUDOCODE:
  bus = get_event_bus()
  bus.subscribe("order.paid", send_receipt)
  bus.publish(DomainEvent(name="order.paid", payload={"id": "123"}))
```

```python
from microtools_core.domain.events import DomainEvent
from microtools_core.runtime import get_event_bus, get_registry

# Inspect all active Microtools in your project
print([p.name for p in get_registry().list_all()])

# Emit a custom event that Audit and Webhooks will automatically capture
get_event_bus().publish(
    DomainEvent(
        name="auth.user_registered",
        payload={"actor_id": "u-1", "email": "alice@example.com"},
        source_plugin="accounts",
    )
)
```
Install the bundled AI agent skill in any repo: `microtools-skill --install .gemini/skills/microtools`.

</details>

---

## 2. `microtools-auth`
**Passwordless magic links, API keys, 6-digit OTP/MFA, IP tracking, support impersonation, and GDPR deletion.**

- **User Flow:** User enters email -> receives single-use link or 6-digit OTP -> verifies -> session IP is logged.
- **Security:** Tokens, OTPs, and API keys are **SHA-256 hashed** before saving; raw secrets are never stored in the database.

<details>
<summary><strong>Pseudocode, Flow &amp; Implementation Example (auth)</strong></summary>

```text
MAGIC LINK FLOW:
  raw_token = random_32_bytes()
  save(hash=sha256(raw_token), expires_at=now + 15m)
  emit("auth.magic_link_requested", email, raw_token)
  ---
  on verify(raw_token):
    find by sha256(raw_token) -> check not used & not expired -> mark_used()
    emit("auth.login_succeeded")
```

```python
from microtools_auth.adapters.django_repo import DjangoMagicLinkRepository
from microtools_auth.application.use_cases import (
    CreateMagicLinkCommand,
    CreateMagicLinkUseCase,
    VerifyMagicLinkUseCase,
)
from microtools_core.runtime import get_event_bus

repo = DjangoMagicLinkRepository()
bus = get_event_bus()

# Step 1: Request link
token, raw_token = CreateMagicLinkUseCase(repo=repo, event_bus=bus).execute(
    CreateMagicLinkCommand(email="alice@example.com", ttl_minutes=15)
)

# Step 2: Verify link when user clicks it
verified = VerifyMagicLinkUseCase(repo=repo, event_bus=bus).execute(raw_token)
```

</details>

---

## 3. `microtools-orgs`
**Multi-tenant workspaces, team invitations, and fail-closed tenant isolation.**

- **Logic Flow:** Every business/workspace gets a unique `org_id`. Invitations convert atomically into `Membership` records (preventing duplicate accepts). `TenantScopedManager` blocks any query run outside `with use_tenant(org_id):`.

<details>
<summary><strong>Pseudocode &amp; Implementation Example (orgs)</strong></summary>

```text
TENANT GUARD FLOW:
  with use_tenant("org-123"):
      Model.objects.all()  # automatically adds .filter(org_id="org-123")
  Model.objects.all()      # outside context -> raises TenantContextError!
```

```python
from microtools_orgs.adapters.django_repo import DjangoOrgRepository
from microtools_orgs.adapters.tenant_guard import use_tenant
from microtools_orgs.application.use_cases import CreateOrgCommand, CreateOrgUseCase

org = CreateOrgUseCase(repo=DjangoOrgRepository()).execute(
    CreateOrgCommand(name="Acme Corp", slug="acme", owner_id="user-1")
)

with use_tenant(org.org_id):
    # Safe, isolated tenant queries here
    ...
```

</details>

---

## 4. `microtools-rbac`
**Scoped Role-Based Access Control (RBAC).**

- **Logic Flow:** Roles hold a set of permissions (e.g. `{"invoices:read", "invoices:write"}` or `{"*"}`). Assignments link `(subject_id, role_name, scope)` so a user can be `"owner"` in Org A and `"viewer"` in Org B.

<details>
<summary><strong>Implementation Example (rbac)</strong></summary>

```python
from microtools_rbac.adapters.django_repo import DjangoRbacRepository
from microtools_rbac.application.use_cases import (
    AssignRoleCommand,
    AssignRoleUseCase,
    CheckPermissionUseCase,
    ensure_role,
)

repo = DjangoRbacRepository()
ensure_role(repo, "editor", frozenset({"docs:read", "docs:write"}))
AssignRoleUseCase(repo=repo).execute(
    AssignRoleCommand(subject_id="user-1", role_name="editor", scope="org-1")
)

allowed = CheckPermissionUseCase(repo=repo).execute("user-1", "docs:write", scope="org-1")
```

</details>

---

## 5. `microtools-billing`
**Subscriptions, Stripe/Paystack/Flutterwave gateways, automatic test/live switching, fallback routing, and credit ledger.**

- **Logic Flow:**
  1. `SmartPaymentRouter` inspects `is_production` (`not settings.DEBUG`) to choose `test_keys` or `live_keys`.
  2. If the primary gateway fails, it automatically retries with your `fallback` gateway.
  3. `ConsumeCreditsUseCase` checks balance >= amount, writes an append-only negative `CreditTransaction`, and emits `billing.credits_depleted` when balance hits `0`.

<details>
<summary><strong>Implementation Example (billing)</strong></summary>

```python
from microtools_billing.adapters.django_repo import DjangoCreditLedger
from microtools_billing.adapters.gateways import GatewayProvider, SmartPaymentRouter
from microtools_billing.application.use_cases import ConsumeCreditsUseCase, GrantCreditsUseCase

router = SmartPaymentRouter(
    test_keys={GatewayProvider.STRIPE: "sk_test_...", GatewayProvider.PAYSTACK: "ps_test_..."},
    live_keys={GatewayProvider.STRIPE: "sk_live_...", GatewayProvider.PAYSTACK: "ps_live_..."},
    is_production=False,
    primary=GatewayProvider.STRIPE,
    fallback=GatewayProvider.PAYSTACK,
)

ledger = DjangoCreditLedger()
GrantCreditsUseCase(ledger=ledger).execute("org-1", amount=100, reason="starter_pack")
balance = ConsumeCreditsUseCase(ledger=ledger).execute("org-1", amount=10, reason="api_usage")
```

</details>

---

## 6. `microtools-notify`
**Email & In-App notifications with built-in templates (no third-party email service required).**

- **Logic Flow:** `RenderAndSendNotificationUseCase` picks a built-in template (`welcome`, `magic_link`, `otp`, `password_reset`, `org_invite`), fills in your variables, sends via `DjangoEmailSender` (SMTP/Console) or `InAppNotificationSender` (DB), and logs `SENT` or `FAILED`.

<details>
<summary><strong>Implementation Example (notify)</strong></summary>

```python
from microtools_notify.adapters.django_email import DjangoEmailSender
from microtools_notify.adapters.django_repo import DjangoNotificationRepository
from microtools_notify.application.use_cases import (
    RenderAndSendCommand,
    RenderAndSendNotificationUseCase,
    SendNotificationUseCase,
)
from microtools_notify.domain.entities import NotificationChannel

send_uc = SendNotificationUseCase(DjangoEmailSender(), DjangoNotificationRepository())
RenderAndSendNotificationUseCase(send_uc).execute(
    RenderAndSendCommand(
        recipient="alice@example.com",
        channel=NotificationChannel.EMAIL,
        template_name="otp",
        context={"code": "482910", "app_name": "Acme"},
    )
)
```

</details>

---

## 7. `microtools-audit`
**Immutable compliance & activity log.**

- **Logic Flow:** Subscribes to `"*"` on `get_event_bus()` so every plugin action is automatically persisted in `AuditLog` (read-only in Admin; `GET /audit/recent/` is staff-only).

<details>
<summary><strong>Implementation Example (audit)</strong></summary>

```python
from microtools_audit.adapters.django_repo import DjangoAuditRepository
from microtools_audit.application.use_cases import RecordAuditCommand, RecordAuditUseCase

RecordAuditUseCase(repo=DjangoAuditRepository()).execute(
    RecordAuditCommand(action="report.exported", actor_id="user-1", subject_id="rep-5")
)
```

</details>

---

## 8. `microtools-files`
**File uploads, signed URLs, and IDOR-protected access.**

- **Logic Flow:** Saves file bytes via `FileStoragePort` (local disk or S3/R2), records metadata, and enforces `owner_id` verification on `GetFileUrlUseCase` / `DeleteFileUseCase` so users cannot access other users' files.

<details>
<summary><strong>Implementation Example (files)</strong></summary>

```python
from microtools_files.adapters.django_repo import DjangoFileRepository
from microtools_files.adapters.django_storage import DjangoFileStorage
from microtools_files.application.use_cases import GetFileUrlUseCase, UploadFileCommand, UploadFileUseCase

storage, repo = DjangoFileStorage(), DjangoFileRepository()
saved = UploadFileUseCase(storage=storage, repo=repo).execute(
    UploadFileCommand(owner_id="user-1", filename="invoice.pdf", content=b"...", content_type="application/pdf")
)
url = GetFileUrlUseCase(storage=storage, repo=repo).execute(saved.file_id, owner_id="user-1")
```

</details>

---

## 9. `microtools-webhooks`
**Outbound HMAC-SHA256 signed webhooks & atomic inbound deduplication.**

- **Logic Flow:** Outbound signs payloads (`X-Microtools-Signature: sha256=...`) and records delivery status. Inbound checks signatures with constant-time `hmac.compare_digest` and uses a DB `unique_together` constraint so duplicate retries are safely ignored.

<details>
<summary><strong>Implementation Example (webhooks)</strong></summary>

```python
from microtools_core.runtime import get_event_bus
from microtools_webhooks.adapters.django_repo import DjangoInboundWebhookRepository
from microtools_webhooks.application.use_cases import IngestInboundWebhookCommand, IngestInboundWebhookUseCase

is_new = IngestInboundWebhookUseCase(
    repo=DjangoInboundWebhookRepository(),
    event_bus=get_event_bus(),
).execute(
    IngestInboundWebhookCommand(
        provider="stripe",
        external_event_id="evt_123",
        event_type="invoice.paid",
        raw_body=request.body,
        signature=request.headers.get("X-Signature", ""),
        secret="whsec_...",
        payload={"amount": 2900},
    )
)
```

</details>

---

## 10. `microtools-settings`
**Dynamic runtime configuration & feature flags.**

- **Logic Flow:** Stores typed JSON values by key in the DB with optional cache lookup and emits `settings.updated` on change (`GET /settings/<key>/` is staff-only).

<details>
<summary><strong>Implementation Example (settings)</strong></summary>

```python
from microtools_settings.adapters.django_repo import DjangoSettingsRepository
from microtools_settings.application.use_cases import (
    GetSettingUseCase,
    IsFeatureEnabledUseCase,
    SetSettingCommand,
    SetSettingUseCase,
)

repo = DjangoSettingsRepository()
SetSettingUseCase(repo=repo).execute(SetSettingCommand(key="new_checkout", value=True))
enabled = IsFeatureEnabledUseCase(GetSettingUseCase(repo=repo)).execute("new_checkout")
```

</details>

---

## 11. `microtools-ratelimit`
**Contextual rate limiting (User, Org, IP, or API key).**

- **Logic Flow:** Tracks fixed-window counters in Django's cache (`LocMem` or `Redis`), emits `ratelimit.exceeded`, and raises `RateLimitExceededError` when the threshold is crossed.

<details>
<summary><strong>Implementation Example (ratelimit)</strong></summary>

```python
from microtools_ratelimit.adapters.django_cache import DjangoCacheRateLimiter
from microtools_ratelimit.application.use_cases import CheckRateLimitUseCase
from microtools_ratelimit.domain.entities import RateLimitRule

CheckRateLimitUseCase(limiter=DjangoCacheRateLimiter()).execute(
    RateLimitRule(key=f"otp:{user_id}", limit=5, window_seconds=300)
)
```

</details>

---

## 12. `microtools-ai`
**Swappable OpenAI, Anthropic, & Gemini providers with fallback and token metering.**

- **Logic Flow:** `SmartLLMRouter` tries your primary provider and automatically falls back to your secondary provider on error. `CompletePromptUseCase` emits `ai.completion_succeeded` with `total_tokens` so `microtools-audit` and `microtools-billing` can track and meter usage.

<details>
<summary><strong>Implementation Example (ai)</strong></summary>

```python
from microtools_ai.adapters.providers import GeminiProvider, OpenAIProvider, SmartLLMRouter
from microtools_ai.application.use_cases import CompletePromptUseCase
from microtools_ai.domain.entities import LLMRequest
from microtools_core.runtime import get_event_bus

router = SmartLLMRouter(
    primary=OpenAIProvider(api_key="sk-..."),
    fallback=GeminiProvider(api_key="AIza..."),
)
resp = CompletePromptUseCase(provider=router, event_bus=get_event_bus()).execute(
    LLMRequest(prompt="Summarize this ticket.", model="gpt-4o-mini"),
    actor_id="user-1",
    org_id="org-1",
)
```

</details>
