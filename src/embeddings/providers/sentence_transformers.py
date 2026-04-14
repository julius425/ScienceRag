from django.conf import settings

from src.core.exceptions import EmbeddingError
from src.core.interfaces import BaseEmbeddingProvider, EmbeddingResult


class SentenceTransformerEmbeddingProvider(BaseEmbeddingProvider):
    def __init__(self) -> None:
        try:
            from sentence_transformers import SentenceTransformer

            self._model_name = settings.EMBEDDING_MODEL
            self._dimension = settings.EMBEDDING_DIMENSION
            self._model = SentenceTransformer(self._model_name)
        except ImportError as exc:
            raise EmbeddingError("sentence-transformers not installed") from exc

    def embed(self, text: str) -> EmbeddingResult:
        try:
            vector = self._model.encode(text, normalize_embeddings=True).tolist()
            return EmbeddingResult(
                vector=vector,
                model=self._model_name,
                token_count=len(text.split()),
            )
        except Exception as exc:
            raise EmbeddingError(f"SentenceTransformer embedding failed: {exc}") from exc

    def embed_batch(self, texts: list[str]) -> list[EmbeddingResult]:
        try:
            vectors = self._model.encode(texts, normalize_embeddings=True).tolist()
            return [
                EmbeddingResult(
                    vector=v,
                    model=self._model_name,
                    token_count=len(t.split()),
                )
                for v, t in zip(vectors, texts, strict=True)
            ]
        except Exception as exc:
            raise EmbeddingError(
                f"SentenceTransformer batch embedding failed: {exc}"
            ) from exc

    def get_dimension(self) -> int:
        return self._dimension

    def get_model_name(self) -> str:
        return self._model_name
