from typing import Protocol

from microtools_ai.domain.entities import LLMRequest, LLMResponse


class LLMProviderPort(Protocol):
    def complete(self, request: LLMRequest) -> LLMResponse: ...
