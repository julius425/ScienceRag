import hashlib
from dataclasses import dataclass
from pathlib import Path

from pypdf import PdfReader


@dataclass
class ParsedPaper:
    raw_text: str
    pages: list[tuple[int, str]]
    page_count: int
    file_hash: str


class PDFParser:
    def parse(self, file_path: Path) -> ParsedPaper:
        file_hash = self._compute_hash(file_path)
        reader = PdfReader(str(file_path))
        pages: list[tuple[int, str]] = []

        for page_number, page in enumerate(reader.pages, start=1):
            page_text = page.extract_text() or ""
            page_text = self._clean_text(page_text)
            if page_text.strip():
                pages.append((page_number, page_text))

        raw_text = "\n\n".join(text for _, text in pages)

        return ParsedPaper(
            raw_text=raw_text,
            pages=pages,
            page_count=len(reader.pages),
            file_hash=file_hash,
        )

    def _clean_text(self, text: str) -> str:
        import re

        text = re.sub(r"\s+", " ", text)
        text = re.sub(r"(\w+)-\n(\w+)", r"\1\2", text)
        return text.strip()

    def _compute_hash(self, file_path: Path) -> str:
        sha256 = hashlib.sha256()
        with file_path.open("rb") as f:
            for chunk in iter(lambda: f.read(8192), b""):
                sha256.update(chunk)
        return sha256.hexdigest()
