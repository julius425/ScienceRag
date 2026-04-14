from django.conf import settings

from src.core.exceptions import LLMError
from src.core.interfaces import BaseLLMProvider, LLMResponse


class OllamaProvider(BaseLLMProvider):
    def __init__(self) -> None:
        import httpx

        self._base_url = settings.OLLAMA_BASE_URL
        self._model = settings.OLLAMA_MODEL
        self._temperature = settings.LLM_TEMPERATURE
        self._max_tokens = settings.LLM_MAX_TOKENS
        self._client = httpx.Client(base_url=self._base_url, timeout=120.0)

    def complete(
        self,
        system_prompt: str,
        user_prompt: str,
        temperature: float | None = None,
        max_tokens: int | None = None,
    ) -> LLMResponse:
        try:
            response = self._client.post(
                "/api/chat",
                json={
                    "model": self._model,
                    "messages": [
                        {"role": "system", "content": system_prompt},
                        {"role": "user", "content": user_prompt},
                    ],
                    "stream": False,
                    "options": {
                        "temperature": temperature or self._temperature,
                        "num_predict": max_tokens or self._max_tokens,
                    },
                },
            )
            response.raise_for_status()
            data = response.json()
            content = data["message"]["content"]
            return LLMResponse(
                content=content,
                model=self._model,
                prompt_tokens=data.get("prompt_eval_count", 0),
                completion_tokens=data.get("eval_count", 0),
            )
        except Exception as exc:
            raise LLMError(f"Ollama completion failed: {exc}") from exc

    def get_model_name(self) -> str:
        return self._model
