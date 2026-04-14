from django.conf import settings
from openai import OpenAI
from tenacity import retry, stop_after_attempt, wait_exponential

from src.core.exceptions import EmbeddingError
from src.core.interfaces import BaseEmbeddingProvider, EmbeddingResult


class OpenAIEmbeddingProvider(BaseEmbeddingProvider):
    def __init__(self) -> None:
        self._client = OpenAI(api_key=settings.OPENAI_API_KEY)
        self._model = settings.EMBEDDING_MODEL
        self._dimension = settings.EMBEDDING_DIMENSION

    @retry(
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=2, max=10),
        reraise=True,
    )
    def embed(self, text: str) -> EmbeddingResult:
        try:
            response = self._client.embeddings.create(
                model=self._model,
                input=text,
            )
            item = response.data[0]
            return EmbeddingResult(
                vector=item.embedding,
                model=self._model,
                token_count=response.usage.total_tokens,
            )
        except Exception as exc:
            raise EmbeddingError(f"OpenAI embedding failed: {exc}") from exc

    @retry(
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=2, max=10),
        reraise=True,
    )
    def embed_batch(self, texts: list[str]) -> list[EmbeddingResult]:
        try:
            response = self._client.embeddings.create(
                model=self._model,
                input=texts,
            )
            return [
                EmbeddingResult(
                    vector=item.embedding,
                    model=self._model,
                    token_count=response.usage.total_tokens // len(texts),
                )
                for item in sorted(response.data, key=lambda x: x.index)
            ]
        except Exception as exc:
            raise EmbeddingError(f"OpenAI batch embedding failed: {exc}") from exc

    def get_dimension(self) -> int:
        return self._dimension

    def get_model_name(self) -> str:
        return self._model
