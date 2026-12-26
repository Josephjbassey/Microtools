import pytest
from microtools_ai.adapters.providers import SmartLLMRouter
from microtools_ai.application.use_cases import CompletePromptUseCase
from microtools_ai.domain.entities import LLMRequest, LLMResponse
from microtools_core.adapters.in_memory_event_bus import InMemoryEventBus
from microtools_core.domain.events import DomainEvent


class FailingProvider:
    def complete(self, request: LLMRequest) -> LLMResponse:
        raise RuntimeError("Rate limited")


class StubProvider:
    def complete(self, request: LLMRequest) -> LLMResponse:
        return LLMResponse(
            content="Hello from fallback!",
            model=request.model,
            provider="gemini",
            input_tokens=10,
            output_tokens=5,
        )


def test_complete_prompt_with_fallback_and_event_emission() -> None:
    router = SmartLLMRouter(primary=FailingProvider(), fallback=StubProvider())
    bus = InMemoryEventBus()
    events: list[DomainEvent] = []
    bus.subscribe("*", events.append)

    resp = CompletePromptUseCase(provider=router, event_bus=bus).execute(
        LLMRequest(prompt="Say hello", model="gemini-2.5-flash"),
        actor_id="u-1",
        org_id="org-1",
    )

    assert resp.content == "Hello from fallback!"
    assert resp.total_tokens == 15
    assert len(events) == 1
    assert events[0].name == "ai.completion_succeeded"
    assert events[0].payload["total_tokens"] == 15


def test_empty_prompt_raises() -> None:
    with pytest.raises(ValueError, match="cannot be empty"):
        LLMRequest(prompt="   ")
