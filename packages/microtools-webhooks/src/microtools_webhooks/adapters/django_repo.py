from microtools_webhooks.django_app.models import (
    WebhookDeliveryModel,
    WebhookEndpointModel,
)
from microtools_webhooks.domain.entities import (
    DeliveryStatus,
    WebhookDelivery,
    WebhookEndpoint,
)


class DjangoWebhookRepository:
    def save_endpoint(self, endpoint: WebhookEndpoint) -> WebhookEndpoint:
        row, _ = WebhookEndpointModel.objects.update_or_create(
            endpoint_id=endpoint.endpoint_id,
            defaults={
                "url": endpoint.url,
                "secret": endpoint.secret,
                "event_patterns": list(endpoint.event_patterns),
                "is_active": endpoint.is_active,
            },
        )
        return WebhookEndpoint(
            endpoint_id=row.endpoint_id,
            url=row.url,
            secret=row.secret,
            event_patterns=tuple(row.event_patterns),
            is_active=row.is_active,
        )

    def list_active_endpoints(self) -> list[WebhookEndpoint]:
        rows = WebhookEndpointModel.objects.filter(is_active=True)
        return [
            WebhookEndpoint(
                endpoint_id=r.endpoint_id,
                url=r.url,
                secret=r.secret,
                event_patterns=tuple(r.event_patterns),
                is_active=r.is_active,
            )
            for r in rows
        ]

    def save_delivery(self, delivery: WebhookDelivery) -> WebhookDelivery:
        row = WebhookDeliveryModel.objects.create(
            delivery_id=delivery.delivery_id,
            endpoint_id=delivery.endpoint_id,
            event_id=delivery.event_id,
            event_name=delivery.event_name,
            status=str(delivery.status),
            response_code=delivery.response_code,
            delivered_at=delivery.delivered_at,
        )
        return WebhookDelivery(
            delivery_id=row.delivery_id,
            endpoint_id=row.endpoint_id,
            event_id=row.event_id,
            event_name=row.event_name,
            status=DeliveryStatus(row.status),
            response_code=row.response_code,
            delivered_at=row.delivered_at,
        )

    def list_deliveries(self, endpoint_id: str, limit: int = 50) -> list[WebhookDelivery]:
        rows = WebhookDeliveryModel.objects.filter(endpoint_id=endpoint_id)[:limit]
        return [
            WebhookDelivery(
                delivery_id=r.delivery_id,
                endpoint_id=r.endpoint_id,
                event_id=r.event_id,
                event_name=r.event_name,
                status=DeliveryStatus(r.status),
                response_code=r.response_code,
                delivered_at=r.delivered_at,
            )
            for r in rows
        ]
from django.db import IntegrityError

from microtools_webhooks.django_app.models import InboundWebhookEventModel
from microtools_webhooks.domain.entities import InboundWebhookEvent


class DjangoInboundWebhookRepository:
    def record_once(self, event: InboundWebhookEvent) -> bool:
        try:
            InboundWebhookEventModel.objects.create(
                provider=event.provider,
                external_event_id=event.external_event_id,
                event_type=event.event_type,
                payload=event.payload,
                received_at=event.received_at,
            )
        except IntegrityError:
            return False
        return True
