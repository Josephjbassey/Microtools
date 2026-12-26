# microtools-webhooks

Outbound HMAC-SHA256 signed webhook delivery and atomic inbound webhook deduplication/idempotency.

## Installation & Setup
```bash
pip install microtools-webhooks
```
```python
INSTALLED_APPS = [..., "microtools_webhooks.django_app"]
```

## Use Cases & Functions

### `DispatchWebhookUseCase(repo, dispatcher)`
Subscribes to `"*"` on `get_event_bus()`, signs payloads with `X-Microtools-Signature: sha256=<hmac>`, posts via `HttpDispatcherPort` (`UrllibHttpDispatcher`), and logs `WebhookDelivery` (`DELIVERED` / `FAILED`).

### `IngestInboundWebhookUseCase(repo, event_bus=None)`
Verifies incoming HMAC-SHA256 signatures in constant time (`hmac.compare_digest`), atomically deduplicates `(provider, external_event_id)` via DB unique constraint, and emits `webhooks.inbound.<provider>.<event_type>` only once.
