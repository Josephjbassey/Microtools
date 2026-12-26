from microtools_core.domain.events import DomainEvent
from microtools_core.ports.event_bus import EventBusPort

from microtools_ai.application.ports import LLMProviderPort
from microtools_ai.domain.entities import LLMRequest, LLMResponse


class CompletePromptUseCase:
    """Execute an LLM completion and emit usage/audit events."""

    def __init__(
        self,
        provider: LLMProviderPort,
        event_bus: EventBusPort | None = None,
    ) -> None:
        self._provider = provider
        self._event_bus = event_bus

    def execute(
        self,
        request: LLMRequest,
        actor_id: str | None = None,
        org_id: str | None = None,
    ) -> LLMResponse:
        try:
            response = self._provider.complete(request)
        except Exception as exc:
            if self._event_bus is not None:
                self._event_bus.publish(
                    DomainEvent(
                        name="ai.completion_failed",
                        payload={
                            "actor_id": actor_id,
                            "org_id": org_id,
                            "model": request.model,
                            "error": str(exc),
                        },
                        source_plugin="ai",
                    )
                )
            raise

        if self._event_bus is not None:
            self._event_bus.publish(
                DomainEvent(
                    name="ai.completion_succeeded",
                    payload={
                        "actor_id": actor_id,
                        "org_id": org_id,
                        "provider": response.provider,
                        "model": response.model,
                        "input_tokens": response.input_tokens,
                        "output_tokens": response.output_tokens,
                        "total_tokens": response.total_tokens,
                    },
                    source_plugin="ai",
                )
            )
        return response
