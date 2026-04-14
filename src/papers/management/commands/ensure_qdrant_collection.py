from django.core.management.base import BaseCommand

from src.embeddings.services import EmbeddingService
from src.retrieval.services import QdrantService


class Command(BaseCommand):
    help = "Ensure Qdrant collection exists with correct configuration"

    def handle(self, *args, **kwargs) -> None:
        embedding_service = EmbeddingService()
        qdrant_service = QdrantService()
        dimension = embedding_service.get_dimension()
        qdrant_service.ensure_collection(dimension=dimension)
        self.stdout.write(
            self.style.SUCCESS(
                f"Qdrant collection ready (dimension={dimension})"
            )
        )
