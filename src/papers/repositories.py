import uuid

from src.papers.documents import PaperDocument
from src.papers.models import Paper, PaperStatus


class PaperRepository:
    def get_by_id(self, paper_id: uuid.UUID) -> Paper:
        from src.core.exceptions import PaperNotFoundError

        try:
            return Paper.objects.get(id=paper_id)
        except Paper.DoesNotExist:
            raise PaperNotFoundError(f"Paper {paper_id} not found")

    def get_by_doi(self, doi: str) -> Paper | None:
        return Paper.objects.filter(doi=doi).first()

    def get_by_file_hash(self, file_hash: str) -> Paper | None:
        return Paper.objects.filter(file_hash=file_hash).first()

    def list_all(self, limit: int = 100, offset: int = 0) -> list[Paper]:
        return list(
            Paper.objects.order_by("-created_at")[offset : offset + limit]
        )

    def count_all(self) -> int:
        return Paper.objects.count()

    def list_ready(self, limit: int = 100, offset: int = 0) -> list[Paper]:
        return list(
            Paper.objects.filter(status=PaperStatus.READY)[offset : offset + limit]
        )

    def count_ready(self) -> int:
        return Paper.objects.filter(status=PaperStatus.READY).count()

    def update_status(
        self,
        paper: Paper,
        status: PaperStatus,
        error_message: str = "",
    ) -> Paper:
        paper.status = status
        paper.error_message = error_message
        paper.save(update_fields=["status", "error_message", "updated_at"])
        return paper

    def set_chunk_count(self, paper: Paper, count: int) -> Paper:
        paper.chunk_count = count
        paper.save(update_fields=["chunk_count", "updated_at"])
        return paper

    def set_mongo_document_id(self, paper: Paper, mongo_id: str) -> Paper:
        paper.mongo_document_id = mongo_id
        paper.save(update_fields=["mongo_document_id", "updated_at"])
        return paper


class PaperDocumentRepository:
    def save(self, doc: PaperDocument) -> PaperDocument:
        doc.save()
        return doc

    def get_by_paper_id(self, paper_id: str) -> PaperDocument | None:
        return PaperDocument.objects(paper_id=paper_id).first()

    def delete_by_paper_id(self, paper_id: str) -> None:
        PaperDocument.objects(paper_id=paper_id).delete()
