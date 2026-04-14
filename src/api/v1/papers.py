import uuid

from django.core.files.base import ContentFile
from ninja import File, Router, UploadedFile
from ninja.errors import HttpError

from src.core.exceptions import (
    PaperAlreadyExistsError,
    PaperFileTooLargeError,
    PaperNotFoundError,
)
from src.papers.models import Paper, PaperStatus
from src.papers.repositories import PaperRepository
from src.papers.schemas import (
    PaperCreateSchema,
    PaperListResponseSchema,
    PaperResponseSchema,
)
from src.users.auth import APIKeyAuth

router = Router(auth=APIKeyAuth())
_repo = PaperRepository()


@router.post("", response={201: PaperResponseSchema})
def create_paper(
    request,
    payload: PaperCreateSchema,
    file: UploadedFile = File(...),
):
    from src.core.exceptions import PaperAlreadyExistsError
    from src.papers.tasks import ingest_paper_task

    if payload.doi:
        existing = _repo.get_by_doi(payload.doi)
        if existing:
            raise HttpError(409, f"Paper with DOI {payload.doi} already exists")

    paper = Paper.objects.create(
        title=payload.title,
        authors=payload.authors,
        abstract=payload.abstract,
        doi=payload.doi or None,
        arxiv_id=payload.arxiv_id or None,
        year=payload.year,
        journal=payload.journal,
        keywords=payload.keywords,
        status=PaperStatus.PENDING,
    )

    paper.file.save(f"{paper.id}.pdf", ContentFile(file.read()), save=True)

    ingest_paper_task.delay(str(paper.id), paper.file.path)

    return 201, paper


@router.get("", response=PaperListResponseSchema)
def list_papers(request, limit: int = 20, offset: int = 0):
    total = _repo.count_ready()
    items = _repo.list_ready(limit=limit, offset=offset)
    return PaperListResponseSchema(
        items=items,
        total=total,
        limit=limit,
        offset=offset,
    )


@router.get("/{paper_id}", response=PaperResponseSchema)
def get_paper(request, paper_id: uuid.UUID):
    try:
        return _repo.get_by_id(paper_id)
    except PaperNotFoundError:
        raise HttpError(404, "Paper not found")


@router.delete("/{paper_id}", response={204: None})
def delete_paper(request, paper_id: uuid.UUID):
    try:
        paper = _repo.get_by_id(paper_id)
    except PaperNotFoundError:
        raise HttpError(404, "Paper not found")

    from src.papers.services import PaperIngestionService
    from src.retrieval.services import QdrantService

    PaperIngestionService().delete_paper_data(paper_id)
    QdrantService().delete_paper_vectors(str(paper_id))
    paper.delete()

    return 204, None
