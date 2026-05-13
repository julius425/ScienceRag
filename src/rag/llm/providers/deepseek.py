from django.conf import settings
from openai import OpenAI, RateLimitError
from tenacity import retry, retry_if_exception_type, stop_after_attempt, wait_exponential

from src.core.exceptions import LLMError, LLMRateLimitError
from src.core.interfaces import BaseLLMProvider, LLMResponse


class DeepSeekProvider(BaseLLMProvider):
    def __init__(self) -> None:
        self._client = OpenAI(
            api_key=settings.DEEPSEEK_API_KEY,
            base_url=settings.DEEPSEEK_BASE_URL,
        )
        self._model = settings.LLM_MODEL
        self._temperature = settings.LLM_TEMPERATURE
        self._max_tokens = settings.LLM_MAX_TOKENS

    @retry(
        retry=retry_if_exception_type(LLMRateLimitError),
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
            response = self._client.chat.completions.create(
                model=self._model,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt},
                ],
                temperature=temperature or self._temperature,
                max_tokens=max_tokens or self._max_tokens,
            )
            choice = response.choices[0]
            return LLMResponse(
                content=choice.message.content or "",
                model=self._model,
                prompt_tokens=response.usage.prompt_tokens,  # type: ignore[union-attr]
                completion_tokens=response.usage.completion_tokens,  # type: ignore[union-attr]
            )
        except RateLimitError as exc:
            raise LLMRateLimitError("DeepSeek rate limit reached") from exc
        except Exception as exc:
            raise LLMError(f"DeepSeek completion failed: {exc}") from exc

    def get_model_name(self) -> str:
        return self._model
