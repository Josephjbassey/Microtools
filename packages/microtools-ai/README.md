# microtools-ai

Swappable LLM provider (`OpenAIProvider`, `AnthropicProvider`, `GeminiProvider`), automatic fallback router, and token/usage event metering.

## Installation & Setup
```bash
pip install microtools-ai
```
```python
INSTALLED_APPS = [..., "microtools_ai.django_app"]
```

## Use Cases & Functions

### `CompletePromptUseCase(provider: LLMProviderPort, event_bus=None)`
Executes an `LLMRequest` and emits `ai.completion_succeeded` (with `actor_id`, `org_id`, `provider`, `model`, `total_tokens`) or `ai.completion_failed`.

### `SmartLLMRouter(primary, fallback=None)`
Automatically falls back to a secondary LLM provider if the primary provider fails or times out:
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
    LLMRequest(prompt="Summarize this invoice.", model="gpt-4o-mini"),
    actor_id="user-1",
    org_id="org-1",
)
```
