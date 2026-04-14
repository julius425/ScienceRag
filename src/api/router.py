from ninja import NinjaAPI
from ninja.errors import ValidationError

from src.api.v1.auth import router as auth_router
from src.api.v1.papers import router as papers_router
from src.api.v1.rag import router as rag_router
from src.api.v1.users import router as users_router

api = NinjaAPI(
    title="ScienceRAG API",
    version="1.0.0",
    description="RAG system for scientific papers on LLM-based Raman spectroscopy",
    urls_namespace="api",
)


@api.exception_handler(ValidationError)
def validation_error_handler(request, exc):
    return api.create_response(request, {"detail": exc.errors}, status=422)


api.add_router("/v1/auth/", auth_router, tags=["Auth"])
api.add_router("/v1/papers/", papers_router, tags=["Papers"])
api.add_router("/v1/rag/", rag_router, tags=["RAG"])
api.add_router("/v1/users/", users_router, tags=["Users"])
