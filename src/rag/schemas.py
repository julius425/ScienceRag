from ninja import Schema


class RAGQuerySchema(Schema):
    question: str
    top_k: int = 5
    score_threshold: float = 0.3
    paper_ids: list[str] | None = None


class SourceChunkSchema(Schema):
    paper_id: str
    paper_title: str
    chunk_index: int
    page_number: int | None
    text: str
    score: float


class RAGResponseSchema(Schema):
    answer: str
    sources: list[SourceChunkSchema]
    model: str
    prompt_tokens: int
    completion_tokens: int
