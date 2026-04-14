from django.db import models

from src.core.models import BaseModel


class PaperStatus(models.TextChoices):
    PENDING = "pending", "Pending"
    PROCESSING = "processing", "Processing"
    READY = "ready", "Ready"
    FAILED = "failed", "Failed"


class Paper(BaseModel):
    title = models.CharField(max_length=512)
    authors = models.JSONField(default=list)
    abstract = models.TextField(blank=True)
    doi = models.CharField(max_length=256, blank=True, unique=True, null=True)
    arxiv_id = models.CharField(max_length=64, blank=True, null=True, unique=True)
    year = models.PositiveSmallIntegerField(null=True, blank=True)
    journal = models.CharField(max_length=256, blank=True)
    keywords = models.JSONField(default=list)
    file = models.FileField(upload_to="papers/", blank=True)
    file_hash = models.CharField(max_length=64, blank=True)
    status = models.CharField(
        max_length=16,
        choices=PaperStatus.choices,
        default=PaperStatus.PENDING,
    )
    error_message = models.TextField(blank=True)
    chunk_count = models.PositiveIntegerField(default=0)
    mongo_document_id = models.CharField(max_length=64, blank=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self) -> str:
        return self.title
