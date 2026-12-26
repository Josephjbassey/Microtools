import pytest
from microtools_ai.application.use_cases import CompletePromptUseCase
from microtools_ai.domain.entities import LLMRequest, LLMResponse
from microtools_audit.django_app.models import AuditLog
from microtools_core.runtime import get_event_bus


class StubDjangoProvider:
    def complete(self, request: LLMRequest) -> LLMResponse:
        return LLMResponse(
            content="OK",
            model=request.model,
            provider="openai",
            input_tokens=12,
            output_tokens=8,
        )


@pytest.mark.django_db
def test_ai_completion_logs_to_audit() -> None:
    resp = CompletePromptUseCase(
        provider=StubDjangoProvider(),
        event_bus=get_event_bus(),
    ).execute(LLMRequest(prompt="Summarize"), actor_id="u-9", org_id="org-9")

    assert resp.total_tokens == 20
    assert AuditLog.objects.filter(action="ai.completion_succeeded", actor_id="u-9").exists()
