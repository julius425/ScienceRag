import pytest

from src.embeddings.services import EmbeddingService


@pytest.mark.unit
class TestEmbeddingService:
    def test_embed_text_returns_vector(self, mock_embedding_provider):
        service = EmbeddingService(provider=mock_embedding_provider)
        result = service.embed_text("Raman spectrum peak at 1000 cm-1")
        assert len(result.vector) == 1536
        mock_embedding_provider.embed.assert_called_once()

    def test_embed_chunks_batches_correctly(self, mock_embedding_provider):
        from src.core.interfaces import EmbeddingResult

        mock_embedding_provider.embed_batch.return_value = [
            EmbeddingResult(vector=[0.1] * 1536, model="mock", token_count=5)
            for _ in range(5)
        ]
        service = EmbeddingService(provider=mock_embedding_provider)
        texts = [f"chunk {i}" for i in range(5)]
        vectors = service.embed_chunks(texts)
        assert len(vectors) == 5
        assert all(len(v) == 1536 for v in vectors)

    def test_get_dimension(self, mock_embedding_provider):
        service = EmbeddingService(provider=mock_embedding_provider)
        assert service.get_dimension() == 1536
