import re
from typing import Any, Literal, Protocol, TypedDict
from src.utils.chunk_utils import MarkdownHeaderChunker, RecursiveChunker

FileExtension = Literal["xlsx", "xls", "csv", "docx", "html", "md", "pdf"]
ReaderCategory = Literal["excel", "xml", "md", "pdf"]


class ChunkItem(TypedDict):
    text: str
    metadata: dict[str, Any]


class FileReaderProtocol(Protocol):
    def get_chunks(self, file_bytes: bytes) -> list[ChunkItem] | str: ...


# class for excel type of file reading -----------------/
class ExcelReader:
    def get_chunks(self, file_bytes: bytes) -> str:
        try:
            print("excel reader is called")
            return ""
        except Exception as e:
            raise Exception(f"Error has happened while parsing the file: {e}")


# main class for the xml reader -------------------------/
class XMLReader:
    def get_chunks(self, file_bytes: bytes) -> str:
        try:
            print("xml reader is done reading")
            return ""
        except Exception as e:
            raise Exception(f"Error has happened while parsing: {e}")


# main class for the markdown reader --------------------/
class MarkdownReader:

    # main constructor ----------/
    def __init__(self,markdown_chunker:MarkdownHeaderChunker,recusrive_chunker:RecursiveChunker):
        self.markdown_chunker=markdown_chunker
        self.recusrive_chunker=recusrive_chunker

    def ensure_headers(self, text: str) -> str:
        """Add # and ## headers if the markdown text has none."""
        has_h1 = bool(re.search(r"^#\s+", text, re.MULTILINE))
        has_h2 = bool(re.search(r"^##\s+", text, re.MULTILINE))
        if not has_h1 and not has_h2:
            return f"# Document\n## Content\n\n{text}"
        if not has_h1:
            return f"# Document\n\n{text}"
        return text

    def get_chunks(self, file_bytes: bytes) -> list[ChunkItem]:
        try:
            text = self.ensure_headers(file_bytes.decode("utf-8"))
            header_docs = self.markdown_chunker.split(text)

            # second breaking for higher page_content -.
            final_docs = self.recusrive_chunker.split_docs(header_docs)

            return [{"text": doc.page_content, "metadata": doc.metadata} for doc in final_docs]
        except Exception as e:
            raise Exception(f"Error has happened while parsing: {e}")

    def read(self, file_bytes: bytes) -> list[ChunkItem]:
        return self.get_chunks(file_bytes)


# main class for the pdf reader -------------------------/
class PdfReaderAdapter:
    def get_chunks(self, file_bytes: bytes) -> str:
        try:
            print("pdf reader is called")
            return ""
        except Exception as e:
            raise Exception(f"Error has happened while parsing: {e}")


# main class for the file reader ------------------------/
class FileReaderAdapter:
    file_read_strategy: FileReaderProtocol | None = None

    def __init__(self, reader_map: dict[ReaderCategory, FileReaderProtocol]):
        self.reader_map = reader_map

    def __fileMap(self, fileType: ReaderCategory) -> FileReaderProtocol:
        try:
            if fileType in self.reader_map:
                return self.reader_map[fileType]
            raise Exception("Error has happened: Invalid file type")
        except Exception as e:
            raise Exception(f"Error has happened while reading the file: {e}")

    def __getFileReader(self, ext: FileExtension) -> FileReaderProtocol:
        try:
            fileType: dict[FileExtension, ReaderCategory] = {
                "xlsx": "excel",
                "xls": "excel",
                "csv": "excel",
                "docx": "xml",
                "html": "xml",
                "md": "md",
                "pdf": "pdf",
            }
            if ext in fileType:
                return self.__fileMap(fileType[ext])
            raise Exception("Unsupported file type")
        except Exception as e:
            raise Exception(f"Error has happened: {e}")

    def setFileReaderStrategy(self, ext: FileExtension) -> None:
        try:
            self.file_read_strategy = self.__getFileReader(ext)
        except Exception as e:
            raise Exception(f"Error has happened: {e}")

    def read(self, file_bytes: bytes) -> list[ChunkItem] | str:
        try:
            if not self.file_read_strategy:
                raise Exception("Reader strategy not set")
            return self.file_read_strategy.get_chunks(file_bytes)
        except Exception as e:
            raise Exception(f"Error has happened {str(e)}")
    