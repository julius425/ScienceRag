from src.core.interfaces import BaseLLMProvider, LLMResponse


class MockLLMProvider(BaseLLMProvider):
    def complete(
        self,
        system_prompt: str,
        user_prompt: str,
        temperature: float | None = None,
        max_tokens: int | None = None,
    ) -> LLMResponse:
        return LLMResponse(
            content=f"Mock answer for: {user_prompt[:100]}",
            model="mock",
            prompt_tokens=10,
            completion_tokens=20,
        )

    def get_model_name(self) -> str:
        return "mock"
