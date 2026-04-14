import structlog

from src.core.exceptions import RAGQueryError
from src.core.interfaces import BaseLLMProvider, BaseEmbeddingProvider
from src.embeddings.services import EmbeddingService
from src.rag.llm.factory import get_llm_provider
from src.rag.prompts.templates import (
    RAG_SYSTEM_PROMPT,
    RAG_USER_PROMPT_TEMPLATE,
    build_context_block,
)
from src.rag.schemas import RAGResponseSchema, SourceChunkSchema
from src.retrieval.services import QdrantService

logger = structlog.get_logger(__name__)


class RAGService:
    def __init__(
        self,
        llm_provider: BaseLLMProvider | None = None,
        embedding_provider: BaseEmbeddingProvider | None = None,
        qdrant_service: QdrantService | None = None,
    ) -> None:
        self._llm = llm_provider or get_llm_provider()
        self._embedding_service = EmbeddingService(provider=embedding_provider)
        self._qdrant = qdrant_service or QdrantService()

    def query(
        self,
        question: str,
        top_k: int = 5,
        score_threshold: float = 0.3,
        paper_ids: list[str] | None = None,
    ) -> RAGResponseSchema:
        if not question.strip():
            raise RAGQueryError("Question cannot be empty")

        logger.info("rag_query_start", question=question[:100], top_k=top_k)

        query_embedding = self._embedding_service.embed_text(question)

        chunks = self._qdrant.search(
            query_vector=query_embedding.vector,
            top_k=top_k,
            paper_ids=paper_ids,
            score_threshold=score_threshold,
        )

        if not chunks:
            return RAGResponseSchema(
                answer=(
                    "No relevant information found in the available papers "
                    "for this question."
                ),
                sources=[],
                model=self._llm.get_model_name(),
                prompt_tokens=0,
                completion_tokens=0,
            )

        context = build_context_block(chunks)
        user_prompt = RAG_USER_PROMPT_TEMPLATE.format(
            context=context,
            question=question,
        )

        llm_response = self._llm.complete(
            system_prompt=RAG_SYSTEM_PROMPT,
            user_prompt=user_prompt,
        )

        logger.info(
            "rag_query_done",
            model=llm_response.model,
            prompt_tokens=llm_response.prompt_tokens,
            completion_tokens=llm_response.completion_tokens,
            source_count=len(chunks),
        )

        return RAGResponseSchema(
            answer=llm_response.content,
            sources=[
                SourceChunkSchema(
                    paper_id=chunk.paper_id,
                    paper_title=chunk.paper_title,
                    chunk_index=chunk.chunk_index,
                    page_number=chunk.page_number,
                    text=chunk.text,
                    score=chunk.score,
                )
                for chunk in chunks
            ],
            model=llm_response.model,
            prompt_tokens=llm_response.prompt_tokens,
            completion_tokens=llm_response.completion_tokens,
        )
