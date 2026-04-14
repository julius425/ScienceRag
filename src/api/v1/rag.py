from ninja import Router
from ninja.errors import HttpError

from src.core.exceptions import RAGQueryError, RetrievalError
from src.rag.schemas import RAGQuerySchema, RAGResponseSchema
from src.rag.services import RAGService
from src.users.auth import APIKeyAuth

router = Router(auth=APIKeyAuth())


@router.post("/query", response=RAGResponseSchema)
def query_rag(request, payload: RAGQuerySchema):
    try:
        service = RAGService()
        return service.query(
            question=payload.question,
            top_k=payload.top_k,
            score_threshold=payload.score_threshold,
            paper_ids=payload.paper_ids,
        )
    except RAGQueryError as exc:
        raise HttpError(400, str(exc))
    except RetrievalError as exc:
        raise HttpError(503, f"Vector search unavailable: {exc}")
    except Exception as exc:
        raise HttpError(500, f"RAG pipeline error: {exc}")
