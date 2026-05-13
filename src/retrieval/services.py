import uuid

import structlog
from django.conf import settings
from qdrant_client import QdrantClient
from qdrant_client.http import models as qdrant_models

from src.core.exceptions import CollectionNotFoundError, RetrievalError
from src.retrieval.schemas import RetrievedChunk

logger = structlog.get_logger(__name__)


def _build_client() -> QdrantClient:
    if settings.QDRANT_URL:
        return QdrantClient(
            url=settings.QDRANT_URL,
            api_key=settings.QDRANT_API_KEY or None,
        )
    return QdrantClient(host=settings.QDRANT_HOST, port=settings.QDRANT_PORT)


class QdrantService:
    def __init__(self, client: QdrantClient | None = None) -> None:
        self._client = client or _build_client()
        self._collection = settings.QDRANT_COLLECTION_NAME

    def ensure_collection(self, dimension: int) -> None:
        existing = [c.name for c in self._client.get_collections().collections]
        if self._collection not in existing:
            self._client.create_collection(
                collection_name=self._collection,
                vectors_config=qdrant_models.VectorParams(
                    size=dimension,
                    distance=qdrant_models.Distance.COSINE,
                ),
            )
            logger.info("qdrant_collection_created", collection=self._collection)

    def upsert_paper_chunks(
        self,
        paper_id: str,
        paper_title: str,
        chunks: list,
        vectors: list[list[float]],
    ) -> None:
        if not self._collection_exists():
            raise CollectionNotFoundError(
                f"Collection {self._collection} does not exist. "
                "Run ensure_collection first."
            )

        points = [
            qdrant_models.PointStruct(
                id=str(uuid.uuid4()),
                vector=vector,
                payload={
                    "paper_id": paper_id,
                    "paper_title": paper_title,
                    "chunk_index": chunk.chunk_index,
                    "text": chunk.text,
                    "page_number": chunk.page_number,
                    "token_count": chunk.token_count,
                },
            )
            for chunk, vector in zip(chunks, vectors, strict=True)
        ]

        self._client.upsert(
            collection_name=self._collection,
            points=points,
        )
        logger.info(
            "qdrant_upsert_done",
            paper_id=paper_id,
            chunk_count=len(points),
        )

    def search(
        self,
        query_vector: list[float],
        top_k: int = 5,
        paper_ids: list[str] | None = None,
        score_threshold: float = 0.3,
    ) -> list[RetrievedChunk]:
        if not self._collection_exists():
            raise CollectionNotFoundError(
                f"Collection {self._collection} does not exist."
            )

        query_filter = None
        if paper_ids:
            query_filter = qdrant_models.Filter(
                must=[
                    qdrant_models.FieldCondition(
                        key="paper_id",
                        match=qdrant_models.MatchAny(any=paper_ids),
                    )
                ]
            )

        try:
            results = self._client.search(
                collection_name=self._collection,
                query_vector=query_vector,
                limit=top_k,
                query_filter=query_filter,
                score_threshold=score_threshold,
            )
        except Exception as exc:
            raise RetrievalError(f"Qdrant search failed: {exc}") from exc

        return [
            RetrievedChunk(
                chunk_index=r.payload.get("chunk_index", 0),  # type: ignore[union-attr]
                text=r.payload.get("text", ""),  # type: ignore[union-attr]
                paper_id=r.payload.get("paper_id", ""),  # type: ignore[union-attr]
                paper_title=r.payload.get("paper_title", ""),  # type: ignore[union-attr]
                page_number=r.payload.get("page_number"),  # type: ignore[union-attr]
                score=r.score,
                qdrant_point_id=str(r.id),
            )
            for r in results
        ]

    def delete_paper_vectors(self, paper_id: str) -> None:
        if not self._collection_exists():
            logger.info(
                "qdrant_vectors_delete_skipped",
                paper_id=paper_id,
                reason="collection_missing",
            )
            return

        self._client.delete(
            collection_name=self._collection,
            points_selector=qdrant_models.FilterSelector(
                filter=qdrant_models.Filter(
                    must=[
                        qdrant_models.FieldCondition(
                            key="paper_id",
                            match=qdrant_models.MatchValue(value=paper_id),
                        )
                    ]
                )
            ),
        )
        logger.info("qdrant_vectors_deleted", paper_id=paper_id)

    def _collection_exists(self) -> bool:
        existing = [c.name for c in self._client.get_collections().collections]
        return self._collection in existing
