# microtools-notify

Multi-channel notification plugin (Email, In-App, Webhook) with built-in templates and swappable sender ports.

## Installation & Setup
```bash
pip install microtools-notify
```
```python
INSTALLED_APPS = [..., "microtools_notify.django_app"]
urlpatterns = [..., path("notify/", include("microtools_notify.django_app.urls"))]
```

## Use Cases & Functions

### `SendNotificationUseCase(sender, repo, event_bus=None)`
Sends a notification via `NotificationSenderPort`, persists `SENT` or `FAILED` status in `NotificationRepositoryPort`, and emits `notify.sent`.
```python
from microtools_core.runtime import get_event_bus
from microtools_notify.adapters.django_email import DjangoEmailSender
from microtools_notify.adapters.django_repo import DjangoNotificationRepository
from microtools_notify.application.use_cases import SendNotificationCommand, SendNotificationUseCase
from microtools_notify.domain.entities import NotificationChannel

SendNotificationUseCase(
    sender=DjangoEmailSender(),
    repo=DjangoNotificationRepository(),
    event_bus=get_event_bus(),
).execute(
    SendNotificationCommand(
        recipient="alice@example.com",
        channel=NotificationChannel.EMAIL,
        subject="Hello",
        body="Welcome to our platform!",
    )
)
```

### `RenderAndSendNotificationUseCase(sender_use_case)`
Renders a built-in template (`welcome`, `magic_link`, `otp`, `password_reset`, `org_invite`) and sends it:
```python
from microtools_notify.application.use_cases import RenderAndSendCommand, RenderAndSendNotificationUseCase

RenderAndSendNotificationUseCase(sender_uc).execute(
    RenderAndSendCommand(
        recipient="alice@example.com",
        channel=NotificationChannel.EMAIL,
        template_name="otp",
        context={"code": "482910", "app_name": "Acme"},
    )
)
```

### `ListNotificationsUseCase(repo)`
Lists notifications for a specific `recipient`.

## Adapters
- `DjangoEmailSender`: Uses Django `send_mail()` (works with SMTP, Console, or LocMem—no third-party API required).
- `InAppNotificationSender`: Persists `NotificationChannel.IN_APP` messages directly to `NotificationLog`.

## Security
- `GET /notify/recipient/?recipient=...` requires login (`401`) and blocks querying another user's notifications (`403` unless `is_staff`).
