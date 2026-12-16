from langchain_core.documents import Document
from langchain_text_splitters import (
    MarkdownHeaderTextSplitter,
    RecursiveCharacterTextSplitter,
)


class MarkdownHeaderChunker:
    """Splits Markdown text by heading hierarchy (#, ##, ###) and preserves header metadata."""

    def __init__(self, headers_to_split_on: list[tuple[str, str]] | None = None):
        self.splitter = MarkdownHeaderTextSplitter(
            headers_to_split_on=headers_to_split_on
            or [("#", "H1"), ("##", "H2"), ("###", "H3")]
        )

    def split(self, text: str) -> list[Document]:
        return self.splitter.split_text(text)


class RecursiveChunker:
    """Splits raw text or oversized Document chunks into bounded sizes with overlap."""

    def __init__(self, chunk_size: int = 800, chunk_overlap: int = 150):
        self.splitter = RecursiveCharacterTextSplitter(
            chunk_size=chunk_size,
            chunk_overlap=chunk_overlap,
        )

    def split_text(self, text: str) -> list[str]:
        return self.splitter.split_text(text)

    def split_docs(self, docs: list[Document]) -> list[Document]:
        return self.splitter.split_documents(docs)