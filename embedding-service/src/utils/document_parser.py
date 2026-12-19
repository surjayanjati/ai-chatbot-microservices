import io
from typing import List


class DocumentParser:
    """Modular parser for extracting text chunks from uploaded documents."""

    def parse(self, file_bytes: bytes, filename: str, content_type: str = "") -> str:
        lower = filename.lower()
        if lower.endswith(".pdf") or "pdf" in content_type.lower():
            return self._parse_pdf(file_bytes)
        return file_bytes.decode("utf-8", errors="replace")

    def _parse_pdf(self, file_bytes: bytes) -> str:
        try:
            from pypdf import PdfReader

            reader = PdfReader(io.BytesIO(file_bytes))
            return "\n".join(page.extract_text() or "" for page in reader.pages)
        except Exception:
            return file_bytes.decode("utf-8", errors="replace")

    def chunk_text(self, text: str, chunk_size: int = 800, overlap: int = 100) -> List[str]:
        cleaned = " ".join(text.split())
        if not cleaned:
            return []
        chunks: List[str] = []
        start = 0
        while start < len(cleaned):
            end = start + chunk_size
            chunks.append(cleaned[start:end])
            start += max(1, chunk_size - overlap)
        return chunks
