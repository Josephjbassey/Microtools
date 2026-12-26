from dataclasses import dataclass
from enum import StrEnum


class AIProvider(StrEnum):
    OPENAI = "openai"
    ANTHROPIC = "anthropic"
    GEMINI = "gemini"


@dataclass(frozen=True)
class LLMRequest:
    prompt: str
    model: str = "gpt-4o-mini"
    system_prompt: str = ""
    max_tokens: int = 512
    temperature: float = 0.2

    def __post_init__(self) -> None:
        if not self.prompt.strip():
            raise ValueError("Prompt cannot be empty.")
        if self.max_tokens <= 0:
            raise ValueError("max_tokens must be positive.")


@dataclass(frozen=True)
class LLMResponse:
    content: str
    model: str
    provider: str
    input_tokens: int = 0
    output_tokens: int = 0

    @property
    def total_tokens(self) -> int:
        return self.input_tokens + self.output_tokens
