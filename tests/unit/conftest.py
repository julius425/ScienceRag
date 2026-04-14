import pytest

from src.core.interfaces import EmbeddingResult, LLMResponse


@pytest.fixture
def mock_llm_provider(mocker):
    provider = mocker.MagicMock()
    provider.complete.return_value = LLMResponse(
        content="Test answer about Raman spectroscopy.",
        model="mock",
        prompt_tokens=100,
        completion_tokens=50,
    )
    provider.get_model_name.return_value = "mock"
    return provider


@pytest.fixture
def mock_embedding_provider(mocker):
    provider = mocker.MagicMock()
    provider.embed.return_value = EmbeddingResult(
        vector=[0.1] * 1536,
        model="mock",
        token_count=10,
    )
    provider.embed_batch.return_value = [
        EmbeddingResult(vector=[0.1] * 1536, model="mock", token_count=10)
    ]
    provider.get_dimension.return_value = 1536
    provider.get_model_name.return_value = "mock"
    return provider


@pytest.fixture
def mock_qdrant_service(mocker):
    from src.retrieval.schemas import RetrievedChunk

    service = mocker.MagicMock()
    service.search.return_value = [
        RetrievedChunk(
            chunk_index=0,
            text="Raman spectroscopy combined with LLMs enables automated peak identification.",
            paper_id="paper-123",
            paper_title="LLM-based Raman Analysis",
            page_number=5,
            score=0.92,
            qdrant_point_id="point-abc",
        )
    ]
    return service
