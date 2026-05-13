import uuid
from typing import Annotated, Optional

from django.core.files.base import ContentFile
from ninja import File, Form, Router, UploadedFile
from ninja.errors import HttpError

from src.core.exceptions import (
    PaperNotFoundError,
)
from src.papers.models import Paper, PaperStatus
from src.papers.repositories import PaperRepository
from src.papers.schemas import (
    PaperListResponseSchema,
    PaperResponseSchema,
)
from src.users.auth import APIKeyAuth

router = Router(auth=APIKeyAuth())
_repo = PaperRepository()


@router.post("", response={201: PaperResponseSchema})
def create_paper(
    request,
    file: UploadedFile = File(...),
    title: Annotated[str, Form()] = ...,
    authors: Annotated[str, Form()] = "",
    abstract: Annotated[str, Form()] = "",
    doi: Annotated[Optional[str], Form()] = None,
    arxiv_id: Annotated[Optional[str], Form()] = None,
    year: Annotated[Optional[int], Form()] = None,
    journal: Annotated[str, Form()] = "",
    keywords: Annotated[str, Form()] = "",
):
    from src.papers.tasks import ingest_paper_task

    authors_list = [a.strip() for a in authors.split(",") if a.strip()] if authors else []
    keywords_list = [k.strip() for k in keywords.split(",") if k.strip()] if keywords else []

    if doi:
        existing = _repo.get_by_doi(doi)
        if existing:
            raise HttpError(409, f"Paper with DOI {doi} already exists")

    paper = Paper.objects.create(
        title=title,
        authors=authors_list,
        abstract=abstract,
        doi=doi or None,
        arxiv_id=arxiv_id or None,
        year=year,
        journal=journal,
        keywords=keywords_list,
        status=PaperStatus.PENDING,
    )

    paper.file.save(f"{paper.id}.pdf", ContentFile(file.read()), save=True)

    ingest_paper_task.delay(str(paper.id), paper.file.path)

    return 201, paper


@router.get("", response=PaperListResponseSchema)
def list_papers(request, limit: int = 20, offset: int = 0):
    total = _repo.count_all()
    items = _repo.list_all(limit=limit, offset=offset)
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
