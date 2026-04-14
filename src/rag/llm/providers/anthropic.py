from django.conf import settings
from tenacity import retry, stop_after_attempt, wait_exponential

from src.core.exceptions import LLMError, LLMRateLimitError
from src.core.interfaces import BaseLLMProvider, LLMResponse


class AnthropicProvider(BaseLLMProvider):
    def __init__(self) -> None:
        import anthropic

        self._client = anthropic.Anthropic(api_key=settings.ANTHROPIC_API_KEY)
        self._model = settings.LLM_MODEL
        self._temperature = settings.LLM_TEMPERATURE
        self._max_tokens = settings.LLM_MAX_TOKENS

    @retry(
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=2, min=4, max=30),
        reraise=True,
    )
    def complete(
        self,
        system_prompt: str,
        user_prompt: str,
        temperature: float | None = None,
        max_tokens: int | None = None,
    ) -> LLMResponse:
        try:
            import anthropic

            response = self._client.messages.create(
                model=self._model,
                max_tokens=max_tokens or self._max_tokens,
                temperature=temperature or self._temperature,
                system=system_prompt,
                messages=[{"role": "user", "content": user_prompt}],
            )
            content = response.content[0]
            text = content.text if hasattr(content, "text") else ""
            return LLMResponse(
                content=text,
                model=self._model,
                prompt_tokens=response.usage.input_tokens,
                completion_tokens=response.usage.output_tokens,
            )
        except anthropic.RateLimitError as exc:
            raise LLMRateLimitError("Anthropic rate limit reached") from exc
        except Exception as exc:
            raise LLMError(f"Anthropic completion failed: {exc}") from exc

    def get_model_name(self) -> str:
        return self._model
