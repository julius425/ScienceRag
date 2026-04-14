from dataclasses import dataclass


@dataclass
class RetrievedChunk:
    chunk_index: int
    text: str
    paper_id: str
    paper_title: str
    page_number: int | None
    score: float
    qdrant_point_id: str
