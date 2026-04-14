from pathlib import Path

import structlog
from celery import shared_task

from src.papers.models import Paper, PaperStatus
from src.papers.repositories import PaperRepository

logger = structlog.get_logger(__name__)


@shared_task(bind=True, max_retries=3, default_retry_delay=60)
def ingest_paper_task(self, paper_id: str, file_path: str) -> dict:
    from src.core.exceptions import PaperIngestionError
    from src.embeddings.services import EmbeddingService
    from src.papers.services import PaperIngestionService
    from src.retrieval.services import QdrantService

    paper_repo = PaperRepository()

    try:
        ingestion_service = PaperIngestionService()
        paper = ingestion_service.ingest(
            paper_id=paper_id,  # type: ignore[arg-type]
            file_path=Path(file_path),
        )

        embedding_service = EmbeddingService()
        qdrant_service = QdrantService()

        from src.papers.documents import PaperDocument

        mongo_doc = PaperDocument.objects(paper_id=paper_id).first()
        if mongo_doc is None:
            raise PaperIngestionError(f"MongoDB document not found for {paper_id}")

        vectors = embedding_service.embed_chunks(
            [chunk.text for chunk in mongo_doc.chunks]
        )

        qdrant_service.upsert_paper_chunks(
            paper_id=paper_id,
            paper_title=paper.title,
            chunks=mongo_doc.chunks,
            vectors=vectors,
        )

        paper_repo.update_status(paper, PaperStatus.READY)

        logger.info("paper_task_completed", paper_id=paper_id)
        return {"paper_id": paper_id, "status": "ready"}

    except Exception as exc:
        logger.error("paper_task_failed", paper_id=paper_id, error=str(exc))
        try:
            paper = paper_repo.get_by_id(paper_id)  # type: ignore[arg-type]
            paper_repo.update_status(paper, PaperStatus.FAILED, error_message=str(exc))
        except Exception:
            pass
        raise self.retry(exc=exc)
