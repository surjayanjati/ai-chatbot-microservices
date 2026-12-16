from src.utils.file_read import (
    ExcelReader,
    XMLReader,
    MarkdownReader,
    PdfReaderAdapter,
    FileReaderAdapter,
    ReaderCategory,
    FileReaderProtocol,
)
from src.utils.file_utils import FileUtils
from src.registry.chunk_registry import recursive_chunker,markdown_chunker
# reader map --------------------------------------/
reader_map: dict[ReaderCategory, FileReaderProtocol] = {
    "excel": ExcelReader(),
    "xml": XMLReader(),
    "md": MarkdownReader(markdown_chunker, recursive_chunker),
    "pdf": PdfReaderAdapter(),
}

# main file reader ------------------------------/
file_reader_adapter = FileReaderAdapter(reader_map)

# file_utils registry -----------------------------/
file_utils = FileUtils(file_reader_adapter)
