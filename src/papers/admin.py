from django.contrib import admin

from src.papers.models import Paper, PaperStatus


@admin.register(Paper)
class PaperAdmin(admin.ModelAdmin):
    list_display = [
        "title",
        "authors_display",
        "year",
        "status",
        "chunk_count",
        "created_at",
    ]
    list_filter = ["status", "year"]
    search_fields = ["title", "doi", "arxiv_id"]
    readonly_fields = [
        "id",
        "file_hash",
        "mongo_document_id",
        "chunk_count",
        "status",
        "error_message",
        "created_at",
        "updated_at",
    ]
    actions = ["trigger_reingestion"]

    @admin.display(description="Authors")
    def authors_display(self, obj: Paper) -> str:
        authors = obj.authors[:3]
        suffix = " et al." if len(obj.authors) > 3 else ""
        return ", ".join(authors) + suffix

    @admin.action(description="Re-ingest selected papers")
    def trigger_reingestion(self, request, queryset):
        from src.papers.tasks import ingest_paper_task

        count = 0
        for paper in queryset.filter(file__isnull=False).exclude(file=""):
            paper.status = PaperStatus.PENDING
            paper.save(update_fields=["status"])
            ingest_paper_task.delay(str(paper.id), paper.file.path)
            count += 1
        self.message_user(request, f"Queued {count} paper(s) for re-ingestion.")
