from pathlib import Path

from django.core.files.base import ContentFile
from django.core.management.base import BaseCommand, CommandParser

from src.papers.models import Paper, PaperStatus


class Command(BaseCommand):
    help = "Ingest a PDF paper directly (synchronous, for dev/testing)"

    def add_arguments(self, parser: CommandParser) -> None:
        parser.add_argument("pdf_path", type=str, help="Path to PDF file")
        parser.add_argument("--title", required=True)
        parser.add_argument("--authors", nargs="+", default=[])
        parser.add_argument("--doi", default="")
        parser.add_argument("--year", type=int, default=None)

    def handle(self, *args, **options) -> None:
        from src.embeddings.services import EmbeddingService
        from src.papers.documents import PaperDocument
        from src.papers.services import PaperIngestionService
        from src.retrieval.services import QdrantService

        pdf_path = Path(options["pdf_path"])
        if not pdf_path.exists():
            self.stderr.write(f"File not found: {pdf_path}")
            return

        paper = Paper.objects.create(
            title=options["title"],
            authors=options["authors"],
            doi=options["doi"] or None,
            year=options["year"],
            status=PaperStatus.PENDING,
        )

        with pdf_path.open("rb") as f:
            paper.file.save(f"{paper.id}.pdf", ContentFile(f.read()), save=True)

        ingestion_service = PaperIngestionService()
        ingestion_service.ingest(paper_id=paper.id, file_path=Path(paper.file.path))

        embedding_service = EmbeddingService()
        qdrant_service = QdrantService()
        qdrant_service.ensure_collection(dimension=embedding_service.get_dimension())

        mongo_doc = PaperDocument.objects(paper_id=str(paper.id)).first()
        if mongo_doc:
            vectors = embedding_service.embed_chunks(
                [chunk.text for chunk in mongo_doc.chunks]
            )
            qdrant_service.upsert_paper_chunks(
                paper_id=str(paper.id),
                paper_title=paper.title,
                chunks=mongo_doc.chunks,
                vectors=vectors,
            )

        paper.status = PaperStatus.READY
        paper.save(update_fields=["status"])

        self.stdout.write(
            self.style.SUCCESS(
                f"Ingested '{paper.title}' (id={paper.id}, chunks={paper.chunk_count})"
            )
        )
