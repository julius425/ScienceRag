import uuid
from datetime import datetime

from ninja import Schema

from src.papers.models import PaperStatus


class PaperCreateSchema(Schema):
    title: str
    authors: list[str] = []
    abstract: str = ""
    doi: str | None = None
    arxiv_id: str | None = None
    year: int | None = None
    journal: str = ""
    keywords: list[str] = []


class PaperResponseSchema(Schema):
    id: uuid.UUID
    title: str
    authors: list[str]
    abstract: str
    doi: str | None
    arxiv_id: str | None
    year: int | None
    journal: str
    keywords: list[str]
    status: PaperStatus
    chunk_count: int
    created_at: datetime
    updated_at: datetime


class PaperListSchema(Schema):
    id: uuid.UUID
    title: str
    authors: list[str]
    status: PaperStatus
    chunk_count: int
    year: int | None
    created_at: datetime


class PaperListResponseSchema(Schema):
    items: list[PaperListSchema]
    total: int
    limit: int
    offset: int
