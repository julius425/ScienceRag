import uuid
from pathlib import Path

import structlog

from src.core.exceptions import PaperAlreadyExistsError, PaperFileTooLargeError
from src.papers.chunker import TextChunker
from src.papers.documents import ChunkDocument, PaperDocument
from src.papers.models import Paper, PaperStatus
from src.papers.parser import PDFParser
from src.papers.repositories import PaperDocumentRepository, PaperRepository

logger = structlog.get_logger(__name__)


class PaperIngestionService:
    def __init__(
        self,
        paper_repo: PaperRepository | None = None,
        doc_repo: PaperDocumentRepository | None = None,
        parser: PDFParser | None = None,
        chunker: TextChunker | None = None,
    ) -> None:
        self._paper_repo = paper_repo or PaperRepository()
        self._doc_repo = doc_repo or PaperDocumentRepository()
        self._parser = parser or PDFParser()
        self._chunker = chunker or TextChunker()

    def ingest(self, paper_id: uuid.UUID, file_path: Path) -> Paper:
        from django.conf import settings

        max_bytes = settings.MAX_PAPER_SIZE_MB * 1024 * 1024
        if file_path.stat().st_size > max_bytes:
            raise PaperFileTooLargeError(
                f"File exceeds {settings.MAX_PAPER_SIZE_MB}MB limit"
            )

        paper = self._paper_repo.get_by_id(paper_id)

        parsed = self._parser.parse(file_path)

        existing = self._paper_repo.get_by_file_hash(parsed.file_hash)
        if existing and existing.id != paper_id:
            raise PaperAlreadyExistsError(
                f"Duplicate paper detected (hash match with {existing.id})"
            )

        paper.file_hash = parsed.file_hash
        paper.save(update_fields=["file_hash", "updated_at"])

        self._paper_repo.update_status(paper, PaperStatus.PROCESSING)

        chunks = self._chunker.chunk_pages(parsed.pages)

        chunk_docs = [
            ChunkDocument(
                chunk_index=c.chunk_index,
                text=c.text,
                page_number=c.page_number,
                token_count=c.token_count,
            )
            for c in chunks
        ]

        existing_doc = self._doc_repo.get_by_paper_id(str(paper_id))
        if existing_doc:
            existing_doc.raw_text = parsed.raw_text
            existing_doc.chunks = chunk_docs
            existing_doc.page_count = parsed.page_count
            mongo_doc = self._doc_repo.save(existing_doc)
        else:
            mongo_doc = self._doc_repo.save(
                PaperDocument(
                    paper_id=str(paper_id),
                    title=paper.title,
                    raw_text=parsed.raw_text,
                    chunks=chunk_docs,
                    page_count=parsed.page_count,
                )
            )

        self._paper_repo.set_mongo_document_id(paper, str(mongo_doc.id))
        self._paper_repo.set_chunk_count(paper, len(chunks))

        logger.info(
            "paper_ingested",
            paper_id=str(paper_id),
            chunk_count=len(chunks),
        )

        return paper

    def delete_paper_data(self, paper_id: uuid.UUID) -> None:
        self._doc_repo.delete_by_paper_id(str(paper_id))
        logger.info("paper_data_deleted", paper_id=str(paper_id))
