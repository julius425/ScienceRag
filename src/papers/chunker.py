import re
from dataclasses import dataclass

import tiktoken
from django.conf import settings


@dataclass
class TextChunk:
    text: str
    chunk_index: int
    page_number: int | None
    token_count: int


class TextChunker:
    def __init__(
        self,
        chunk_size: int | None = None,
        chunk_overlap: int | None = None,
    ) -> None:
        self._chunk_size = chunk_size or settings.CHUNK_SIZE
        self._chunk_overlap = chunk_overlap or settings.CHUNK_OVERLAP
        self._encoder = tiktoken.get_encoding("cl100k_base")

    def _count_tokens(self, text: str) -> int:
        return len(self._encoder.encode(text))

    def _split_into_sentences(self, text: str) -> list[str]:
        pattern = r"(?<=[.!?])\s+"
        return re.split(pattern, text.strip())

    def chunk(self, text: str, page_number: int | None = None) -> list[TextChunk]:
        sentences = self._split_into_sentences(text)
        chunks: list[TextChunk] = []
        current_sentences: list[str] = []
        current_tokens = 0
        chunk_index = 0

        for sentence in sentences:
            sentence_tokens = self._count_tokens(sentence)

            if current_tokens + sentence_tokens > self._chunk_size and current_sentences:
                chunk_text = " ".join(current_sentences)
                chunks.append(
                    TextChunk(
                        text=chunk_text,
                        chunk_index=chunk_index,
                        page_number=page_number,
                        token_count=current_tokens,
                    )
                )
                chunk_index += 1

                overlap_sentences: list[str] = []
                overlap_tokens = 0
                for s in reversed(current_sentences):
                    s_tokens = self._count_tokens(s)
                    if overlap_tokens + s_tokens <= self._chunk_overlap:
                        overlap_sentences.insert(0, s)
                        overlap_tokens += s_tokens
                    else:
                        break

                current_sentences = overlap_sentences
                current_tokens = overlap_tokens

            current_sentences.append(sentence)
            current_tokens += sentence_tokens

        if current_sentences:
            chunk_text = " ".join(current_sentences)
            chunks.append(
                TextChunk(
                    text=chunk_text,
                    chunk_index=chunk_index,
                    page_number=page_number,
                    token_count=current_tokens,
                )
            )

        return chunks

    def chunk_pages(self, pages: list[tuple[int, str]]) -> list[TextChunk]:
        all_chunks: list[TextChunk] = []
        global_index = 0
        for page_number, page_text in pages:
            page_chunks = self.chunk(page_text, page_number=page_number)
            for chunk in page_chunks:
                chunk.chunk_index = global_index
                global_index += 1
            all_chunks.extend(page_chunks)
        return all_chunks
