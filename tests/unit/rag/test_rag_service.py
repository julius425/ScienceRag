import pytest

from src.rag.services import RAGService


@pytest.mark.unit
class TestRAGService:
    def test_query_returns_answer(
        self, mock_llm_provider, mock_embedding_provider, mock_qdrant_service
    ):
        service = RAGService(
            llm_provider=mock_llm_provider,
            embedding_provider=mock_embedding_provider,
            qdrant_service=mock_qdrant_service,
        )
        result = service.query("What is Raman spectroscopy?")

        assert result.answer == "Test answer about Raman spectroscopy."
        assert len(result.sources) == 1
        assert result.sources[0].paper_title == "LLM-based Raman Analysis"
        assert result.model == "mock"

    def test_query_empty_question_raises(
        self, mock_llm_provider, mock_embedding_provider, mock_qdrant_service
    ):
        from src.core.exceptions import RAGQueryError

        service = RAGService(
            llm_provider=mock_llm_provider,
            embedding_provider=mock_embedding_provider,
            qdrant_service=mock_qdrant_service,
        )
        with pytest.raises(RAGQueryError):
            service.query("   ")

    def test_query_no_chunks_returns_no_info_message(
        self, mock_llm_provider, mock_embedding_provider, mock_qdrant_service
    ):
        mock_qdrant_service.search.return_value = []
        service = RAGService(
            llm_provider=mock_llm_provider,
            embedding_provider=mock_embedding_provider,
            qdrant_service=mock_qdrant_service,
        )
        result = service.query("Obscure question with no context")

        assert "No relevant information" in result.answer
        assert result.sources == []
        mock_llm_provider.complete.assert_not_called()

    def test_query_passes_paper_ids_filter(
        self, mock_llm_provider, mock_embedding_provider, mock_qdrant_service
    ):
        service = RAGService(
            llm_provider=mock_llm_provider,
            embedding_provider=mock_embedding_provider,
            qdrant_service=mock_qdrant_service,
        )
        service.query("test question", paper_ids=["paper-1", "paper-2"])

        mock_qdrant_service.search.assert_called_once()
        call_kwargs = mock_qdrant_service.search.call_args.kwargs
        assert call_kwargs["paper_ids"] == ["paper-1", "paper-2"]

    def test_query_source_scores_preserved(
        self, mock_llm_provider, mock_embedding_provider, mock_qdrant_service
    ):
        service = RAGService(
            llm_provider=mock_llm_provider,
            embedding_provider=mock_embedding_provider,
            qdrant_service=mock_qdrant_service,
        )
        result = service.query("Raman peak assignment")
        assert result.sources[0].score == pytest.approx(0.92)
