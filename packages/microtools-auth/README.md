# microtools-auth

Extended authentication plugin: passwordless magic links, scoped API keys, 6-digit OTP/MFA, IP session tracking, audited impersonation, and GDPR account deletion.

## Installation & Setup
```bash
pip install microtools-auth
```
```python
INSTALLED_APPS = [..., "microtools_auth.django_app"]
urlpatterns = [..., path("auth/", include("microtools_auth.django_app.urls"))]
```

## Use Cases & Functions

### Magic Links (`CreateMagicLinkUseCase`, `VerifyMagicLinkUseCase`)
Generates a URL-safe token, stores its SHA-256 hash, enforces single-use + TTL expiry, and emits `auth.magic_link_requested` / `auth.login_succeeded`.
```python
token, raw = CreateMagicLinkUseCase(DjangoMagicLinkRepository(), get_event_bus()).execute(
    CreateMagicLinkCommand(email="alice@example.com", ttl_minutes=15)
)
verified = VerifyMagicLinkUseCase(DjangoMagicLinkRepository(), get_event_bus()).execute(raw)
```

### API Keys (`CreateApiKeyUseCase`, `VerifyApiKeyUseCase`)
Generates `mt_<random>` keys, stores prefix + SHA-256 hash, and supports revocation.

### OTP / MFA (`CreateOtpUseCase`, `VerifyOtpUseCase`)
Generates 6-digit SHA-256 hashed codes with expiry and single-use enforcement; emits `auth.otp_requested` and `auth.otp_verified`.

### IP Session Tracking (`RecordLoginSessionUseCase`)
Logs `ip_address` and `user_agent` per `subject_id` and emits `auth.session_recorded`.

### Audited Impersonation (`StartImpersonationUseCase`, `StopImpersonationUseCase`)
Prevents self-impersonation and emits `auth.impersonation_started` / `auth.impersonation_stopped` with both `actor_id` and `subject_id`.

### GDPR Account Deletion (`DeleteAccountGdprUseCase`)
Purges auth sessions for `subject_id` and emits `auth.user_deleted` so other plugins can delete/anonymize user data.
