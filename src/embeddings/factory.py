from django.conf import settings

from src.core.exceptions import EmbeddingProviderNotConfiguredError
from src.core.interfaces import BaseEmbeddingProvider


def get_embedding_provider() -> BaseEmbeddingProvider:
    provider_name = settings.EMBEDDING_PROVIDER

    if provider_name == "openai":
        from src.embeddings.providers.openai import OpenAIEmbeddingProvider

        return OpenAIEmbeddingProvider()

    if provider_name == "sentence_transformers":
        from src.embeddings.providers.sentence_transformers import (
            SentenceTransformerEmbeddingProvider,
        )

        return SentenceTransformerEmbeddingProvider()

    if provider_name == "mock":
        from src.embeddings.providers.mock import MockEmbeddingProvider

        return MockEmbeddingProvider()

    raise EmbeddingProviderNotConfiguredError(
        f"Unknown embedding provider: {provider_name}. "
        "Supported: openai, sentence_transformers, mock"
    )
