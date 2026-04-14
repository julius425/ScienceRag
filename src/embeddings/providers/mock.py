from django.conf import settings

from src.core.interfaces import BaseEmbeddingProvider, EmbeddingResult


class MockEmbeddingProvider(BaseEmbeddingProvider):
    def embed(self, text: str) -> EmbeddingResult:
        dimension = settings.EMBEDDING_DIMENSION
        return EmbeddingResult(
            vector=[0.1] * dimension,
            model="mock",
            token_count=len(text.split()),
        )

    def embed_batch(self, texts: list[str]) -> list[EmbeddingResult]:
        return [self.embed(t) for t in texts]

    def get_dimension(self) -> int:
        return settings.EMBEDDING_DIMENSION

    def get_model_name(self) -> str:
        return "mock"
