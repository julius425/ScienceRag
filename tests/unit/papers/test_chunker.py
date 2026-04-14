import pytest

from src.papers.chunker import TextChunker


@pytest.mark.unit
class TestTextChunker:
    def test_single_chunk_for_short_text(self):
        chunker = TextChunker(chunk_size=512, chunk_overlap=64)
        text = "Raman spectroscopy is a technique. It uses laser light."
        chunks = chunker.chunk(text)
        assert len(chunks) == 1
        assert chunks[0].chunk_index == 0
        assert "Raman" in chunks[0].text

    def test_multiple_chunks_for_long_text(self):
        chunker = TextChunker(chunk_size=10, chunk_overlap=0)
        sentences = " ".join([f"Sentence {i}." for i in range(50)])
        chunks = chunker.chunk(sentences)
        assert len(chunks) > 1

    def test_chunk_indices_are_sequential(self):
        chunker = TextChunker(chunk_size=10, chunk_overlap=0)
        text = " ".join([f"Sentence {i}." for i in range(30)])
        chunks = chunker.chunk(text)
        for i, chunk in enumerate(chunks):
            assert chunk.chunk_index == i

    def test_page_number_preserved(self):
        chunker = TextChunker(chunk_size=512, chunk_overlap=64)
        text = "Short text about spectroscopy."
        chunks = chunker.chunk(text, page_number=7)
        assert chunks[0].page_number == 7

    def test_empty_text_returns_empty(self):
        chunker = TextChunker(chunk_size=512, chunk_overlap=64)
        chunks = chunker.chunk("")
        assert chunks == []

    def test_chunk_pages_global_index(self):
        chunker = TextChunker(chunk_size=512, chunk_overlap=64)
        pages = [
            (1, "Raman spectroscopy is a spectroscopic technique."),
            (2, "LLMs can be applied to spectral analysis."),
        ]
        chunks = chunker.chunk_pages(pages)
        assert len(chunks) >= 2
        for i, chunk in enumerate(chunks):
            assert chunk.chunk_index == i

    def test_token_count_is_positive(self):
        chunker = TextChunker(chunk_size=512, chunk_overlap=64)
        text = "Raman scattering provides molecular fingerprints."
        chunks = chunker.chunk(text)
        assert all(c.token_count > 0 for c in chunks)
