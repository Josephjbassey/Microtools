# Microtools

**All-in-one, Clean Architecture Django plugin suite.**  
Install **one package** (`pip install microtools-core`) and enable only the modules your project needs—each works **independently** out of the box and **couples automatically** through a shared event bus without cross-app foreign keys or tight coupling.

---

### Quick Navigation
[Overview](#overview) · [1. Core](#1-microtools-core) · [2. Auth](#2-microtools-auth) · [3. Orgs](#3-microtools-orgs) · [4. RBAC](#4-microtools-rbac) · [5. Billing](#5-microtools-billing) · [6. Notify](#6-microtools-notify) · [7. Audit](#7-microtools-audit) · [8. Files](#8-microtools-files) · [9. Webhooks](#9-microtools-webhooks) · [10. Settings](#10-microtools-settings) · [11. RateLimit](#11-microtools-ratelimit) · [12. AI](#12-microtools-ai)

---

## Overview

### Installation
```bash
pip install microtools-core
```

### Enable Only What You Need (`settings.py`)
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
Run `python manage.py migrate` and mount any URLs you want in `urls.py`.

---

## 1. `microtools-core`
**The backbone that connects everything without creating dependencies between plugins.**

- **What it does:** Provides the `DomainEvent` envelope, `PluginRegistry` (so Django knows which plugins are installed), and three swappable `EventBusPort` implementations:
  - `InMemoryEventBus` (default): runs handlers immediately in the same request—zero setup.
  - `AsyncTaskEventBus`: runs handlers in a background thread pool so emails/webhooks don't slow down HTTP responses.
  - `OutboxEventBus`: saves events to a durable outbox store so nothing is lost if the server restarts (no Redis required).
- **Bundled AI Skill:** Run `microtools-skill --install .gemini/skills/microtools` to give your AI coding agent the full Microtools architecture guide.

<details>
<summary><strong>How to use &amp; implement microtools-core</strong></summary>

When one part of your app finishes an action (like creating an order or registering a user), emit a `DomainEvent`. Any installed plugin listening for that event reacts automatically:

```python
from microtools_core.domain.events import DomainEvent
from microtools_core.runtime import get_event_bus

# Publish an event anywhere in your views or services
get_event_bus().publish(
    DomainEvent(
        name="auth.user_registered",
        payload={"actor_id": "user-42", "email": "alice@example.com"},
        source_plugin="accounts",
    )
)
# -> microtools-audit logs it, microtools-notify sends a welcome email,
#    and microtools-rbac assigns the default "member" role automatically.
```

</details>

---

## 2. `microtools-auth`
**Passwordless magic links, scoped API keys, 6-digit OTP/MFA, IP session tracking, audited impersonation, and GDPR account deletion.**

- **What it does:** Replaces repetitive auth boilerplate with secure, SHA-256 hashed tokens and keys (never stored in plaintext).
- **Endpoints:** `POST /auth/magic-link/request/`, `POST /auth/magic-link/verify/`

<details>
<summary><strong>How to use &amp; implement microtools-auth</strong></summary>

1. **Magic-Link Sign-In:** `CreateMagicLinkUseCase` generates a single-use token with a 15-minute expiry, stores only its SHA-256 hash, and emits `auth.magic_link_requested` so `microtools-notify` can email the link. `VerifyMagicLinkUseCase` checks expiry and single-use, then emits `auth.login_succeeded`.
2. **API Keys:** `CreateApiKeyUseCase` generates an `mt_...` key, returns the raw key once to show the user, and saves only the prefix + hash. Use `VerifyApiKeyUseCase` in your API middleware to authenticate requests.
3. **OTP / MFA & IP Tracking:** `CreateOtpUseCase` / `VerifyOtpUseCase` handle 6-digit verification codes, while `RecordLoginSessionUseCase` logs the user's IP address and User-Agent.
4. **Support Impersonation & GDPR:** `StartImpersonationUseCase` lets support staff view a customer's account while recording both `actor_id` and `subject_id` in `microtools-audit`. `DeleteAccountGdprUseCase` deletes the user's sessions and emits `auth.user_deleted` so other plugins can purge their data.

```python
from microtools_auth.adapters.django_repo import DjangoMagicLinkRepository
from microtools_auth.application.use_cases import CreateMagicLinkCommand, CreateMagicLinkUseCase
from microtools_core.runtime import get_event_bus

token, raw_token = CreateMagicLinkUseCase(
    repo=DjangoMagicLinkRepository(),
    event_bus=get_event_bus(),
).execute(CreateMagicLinkCommand(email="alice@example.com", ttl_minutes=15))
```

</details>

---

## 3. `microtools-orgs`
**Multi-tenant organizations, team invitations, memberships, and a fail-closed query guard.**

- **What it does:** Gives your SaaS B2B workspaces (`Organization`), team roles (`Membership`), email invitations (`Invitation`), and `TenantScopedManager`—a Django manager that raises `TenantContextError` if you ever forget to scope a query to an `org_id`.

<details>
<summary><strong>How to use &amp; implement microtools-orgs</strong></summary>

1. **Onboard a Workspace:** `CreateOrgUseCase` creates the organization and automatically adds the creator as `"owner"`.
2. **Invite Teammates:** `InviteMemberUseCase` creates an invite (`orgs.invite_created`) and `AcceptInvitationUseCase` converts it into a membership while preventing duplicate accepts.
3. **Prevent Cross-Tenant Data Leaks:** Attach `objects = TenantScopedManager()` to any model with an `org_id` field, then wrap your view logic in `with use_tenant(org_id):`—unscoped queries fail closed automatically.

```python
from microtools_orgs.adapters.django_repo import DjangoOrgRepository
from microtools_orgs.adapters.tenant_guard import use_tenant
from microtools_orgs.application.use_cases import CreateOrgCommand, CreateOrgUseCase

org = CreateOrgUseCase(repo=DjangoOrgRepository()).execute(
    CreateOrgCommand(name="Acme Corp", slug="acme", owner_id="user-1")
)

with use_tenant(org.org_id):
    # Every TenantScopedManager query inside this block is filtered to org.org_id
    ...
```

</details>

---

## 4. `microtools-rbac`
**Scoped Role-Based Access Control (RBAC) for users and teams.**

- **What it does:** Lets you define roles with granular permissions (e.g., `"invoices:write"`, `"*"` for admins) and assign them globally (`"*"`) or per-organization (`org_id`).
- **Endpoints:** `GET /rbac/check/?subject_id=...&permission=...&scope=...` (auth-guarded).

<details>
<summary><strong>How to use &amp; implement microtools-rbac</strong></summary>

Define roles at startup or during onboarding using `ensure_role`, assign them with `AssignRoleUseCase`, and protect your views with `CheckPermissionUseCase`:

```python
from microtools_rbac.adapters.django_repo import DjangoRbacRepository
from microtools_rbac.application.use_cases import (
    AssignRoleCommand,
    AssignRoleUseCase,
    CheckPermissionUseCase,
    ensure_role,
)

repo = DjangoRbacRepository()
ensure_role(repo, "editor", frozenset({"articles:read", "articles:write"}))
AssignRoleUseCase(repo=repo).execute(
    AssignRoleCommand(subject_id="user-1", role_name="editor", scope="org-1")
)

if not CheckPermissionUseCase(repo=repo).execute("user-1", "articles:write", scope="org-1"):
    raise PermissionError("Access denied")
```

</details>

---

## 5. `microtools-billing`
**Subscriptions, Stripe/Paystack/Flutterwave gateways, automatic test/live switching, fallback routing, and a usage-based credit ledger.**

- **What it does:** Handles flat-rate SaaS plans, multi-gateway payments (with automatic fallback if your primary gateway times out), and atomic credit balances for AI/API usage.

<details>
<summary><strong>How to use &amp; implement microtools-billing</strong></summary>

1. **Multi-Gateway Routing:** `SmartPaymentRouter` selects `test_keys` in development (`DEBUG=True`) and `live_keys` in production (`DEBUG=False`), and falls back to your secondary gateway automatically if the primary fails.
2. **Subscriptions:** `SubscribeUseCase` charges paid plans and emits `billing.subscription_created`.
3. **Credit Ledger:** `GrantCreditsUseCase` adds credits on purchase/renewal; `ConsumeCreditsUseCase` atomically deducts credits and raises `InsufficientCreditsError` if the balance is too low.

```python
from microtools_billing.adapters.django_repo import DjangoBillingRepository, DjangoCreditLedger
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
GrantCreditsUseCase(ledger=ledger).execute("org-1", amount=500, reason="pro_plan_grant")
remaining = ConsumeCreditsUseCase(ledger=ledger).execute("org-1", amount=10, reason="ai_call")
```

</details>

---

## 6. `microtools-notify`
**Email & In-App notifications with built-in templates (no third-party email API required).**

- **What it does:** Sends emails through Django's built-in `send_mail()` (works with your own SMTP server or console backend) or saves in-app notifications directly to the database, using ready-made templates (`welcome`, `magic_link`, `otp`, `password_reset`, `org_invite`).
- **Endpoints:** `GET /notify/recipient/?recipient=...` (IDOR-protected).

<details>
<summary><strong>How to use &amp; implement microtools-notify</strong></summary>

Use `RenderAndSendNotificationUseCase` to render a built-in template and send it via email (`DjangoEmailSender`) or in-app (`InAppNotificationSender`):

```python
from microtools_notify.adapters.django_email import DjangoEmailSender
from microtools_notify.adapters.django_repo import DjangoNotificationRepository
from microtools_notify.application.use_cases import (
    RenderAndSendCommand,
    RenderAndSendNotificationUseCase,
    SendNotificationUseCase,
)
from microtools_notify.domain.entities import NotificationChannel

send_uc = SendNotificationUseCase(
    sender=DjangoEmailSender(),
    repo=DjangoNotificationRepository(),
)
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
**Immutable compliance and activity log.**

- **What it does:** Automatically listens to `"*"` on `get_event_bus()` and records every event (`auth.*`, `orgs.*`, `billing.*`, `files.*`, `ai.*`) in a read-only `AuditLog` table. You can also record custom business events directly.
- **Endpoints:** `GET /audit/recent/` (staff-only).

<details>
<summary><strong>How to use &amp; implement microtools-audit</strong></summary>

```python
from microtools_audit.adapters.django_repo import DjangoAuditRepository
from microtools_audit.application.use_cases import ListRecentAuditsUseCase, RecordAuditCommand, RecordAuditUseCase

repo = DjangoAuditRepository()
RecordAuditUseCase(repo=repo).execute(
    RecordAuditCommand(action="project.exported", actor_id="user-1", subject_id="proj-9")
)
recent = ListRecentAuditsUseCase(repo=repo).execute(limit=20)
```

</details>

---

## 8. `microtools-files`
**File uploads, metadata tracking, signed URLs, and IDOR-protected downloads.**

- **What it does:** Wraps Django's `default_storage` (local filesystem in dev, S3/R2 via `django-storages` in production) behind `FileStoragePort` and enforces `owner_id` checks on URL retrieval and deletion.
- **Endpoints:** `GET /files/<file_id>/url/` (authenticated + owner-checked).

<details>
<summary><strong>How to use &amp; implement microtools-files</strong></summary>

```python
from microtools_files.adapters.django_repo import DjangoFileRepository
from microtools_files.adapters.django_storage import DjangoFileStorage
from microtools_files.application.use_cases import GetFileUrlUseCase, UploadFileCommand, UploadFileUseCase

storage, repo = DjangoFileStorage(), DjangoFileRepository()
saved = UploadFileUseCase(storage=storage, repo=repo).execute(
    UploadFileCommand(owner_id="user-1", filename="contract.pdf", content=b"...", content_type="application/pdf")
)
# Enforces owner_id match (raises PermissionError if another user requests it)
url = GetFileUrlUseCase(storage=storage, repo=repo).execute(saved.file_id, owner_id="user-1")
```

</details>

---

## 9. `microtools-webhooks`
**Outbound HMAC-SHA256 signed webhooks and atomic inbound webhook deduplication.**

- **What it does:**
  - **Outbound:** Automatically signs and POSTs matching `DomainEvent`s to customer-configured webhook URLs (`X-Microtools-Signature: sha256=...`) and logs delivery status.
  - **Inbound:** Verifies incoming Stripe/Paystack/custom signatures in constant time and uses a database unique constraint to guarantee duplicate webhook retries are safely ignored.

<details>
<summary><strong>How to use &amp; implement microtools-webhooks</strong></summary>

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
**Dynamic runtime configuration and feature flags stored in your database.**

- **What it does:** Lets you toggle features or update config values at runtime without redeploying, with optional caching and automatic `settings.updated` audit events.
- **Endpoints:** `GET /settings/<key>/` (staff-only).

<details>
<summary><strong>How to use &amp; implement microtools-settings</strong></summary>

```python
from microtools_settings.adapters.django_repo import DjangoSettingsRepository
from microtools_settings.application.use_cases import (
    GetSettingUseCase,
    IsFeatureEnabledUseCase,
    SetSettingCommand,
    SetSettingUseCase,
)

repo = DjangoSettingsRepository()
SetSettingUseCase(repo=repo).execute(SetSettingCommand(key="ai_assistant", value=True))
enabled = IsFeatureEnabledUseCase(GetSettingUseCase(repo=repo)).execute("ai_assistant")
```

</details>

---

## 11. `microtools-ratelimit`
**Contextual rate limiting to stop OTP, magic-link, and free-tier abuse.**

- **What it does:** Throttles by any context key (`otp:<user_id>`, `ai:<org_id>`, `ip:<addr>`) using Django's built-in cache (LocMem in dev, Redis in production) and emits `ratelimit.exceeded` when triggered.

<details>
<summary><strong>How to use &amp; implement microtools-ratelimit</strong></summary>

```python
from microtools_ratelimit.adapters.django_cache import DjangoCacheRateLimiter
from microtools_ratelimit.application.use_cases import CheckRateLimitUseCase
from microtools_ratelimit.domain.entities import RateLimitRule

# Allows 5 requests per 300 seconds for this user; raises RateLimitExceededError on #6
CheckRateLimitUseCase(limiter=DjangoCacheRateLimiter()).execute(
    RateLimitRule(key=f"otp:{user_id}", limit=5, window_seconds=300)
)
```

</details>

---

## 12. `microtools-ai`
**Swappable LLM providers (OpenAI, Anthropic, Gemini) with automatic fallback and token metering.**

- **What it does:** Gives you a single `CompletePromptUseCase` across OpenAI, Anthropic, and Gemini with zero extra SDK bloat, automatic fallback via `SmartLLMRouter`, and `ai.completion_succeeded` events (including `total_tokens`) for billing/audit tracking.

<details>
<summary><strong>How to use &amp; implement microtools-ai</strong></summary>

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
print(resp.content, resp.total_tokens)
```

</details>
