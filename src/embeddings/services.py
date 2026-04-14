import structlog

from src.core.interfaces import BaseEmbeddingProvider, EmbeddingResult
from src.embeddings.factory import get_embedding_provider

logger = structlog.get_logger(__name__)

BATCH_SIZE = 32


class EmbeddingService:
    def __init__(self, provider: BaseEmbeddingProvider | None = None) -> None:
        self._provider = provider or get_embedding_provider()

    def embed_text(self, text: str) -> EmbeddingResult:
        return self._provider.embed(text)

    def embed_chunks(self, texts: list[str]) -> list[list[float]]:
        results: list[list[float]] = []
        for i in range(0, len(texts), BATCH_SIZE):
            batch = texts[i : i + BATCH_SIZE]
            batch_results = self._provider.embed_batch(batch)
            results.extend(r.vector for r in batch_results)
            logger.debug(
                "embeddings_batch_done",
                batch_start=i,
                batch_size=len(batch),
            )
        return results

    def get_dimension(self) -> int:
        return self._provider.get_dimension()
