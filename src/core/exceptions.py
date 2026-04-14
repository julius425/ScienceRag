class ScienceRAGError(Exception):
    pass


class PaperNotFoundError(ScienceRAGError):
    pass


class PaperAlreadyExistsError(ScienceRAGError):
    pass


class PaperIngestionError(ScienceRAGError):
    pass


class PaperFileTooLargeError(ScienceRAGError):
    pass


class ChunkNotFoundError(ScienceRAGError):
    pass


class EmbeddingError(ScienceRAGError):
    pass


class EmbeddingProviderNotConfiguredError(ScienceRAGError):
    pass


class RetrievalError(ScienceRAGError):
    pass


class CollectionNotFoundError(ScienceRAGError):
    pass


class LLMError(ScienceRAGError):
    pass


class LLMProviderNotConfiguredError(ScienceRAGError):
    pass


class LLMRateLimitError(LLMError):
    pass


class RAGQueryError(ScienceRAGError):
    pass
