import base64
import io
from fastapi import UploadFile
from src.interface.common_interface import FileChunk
from typing import TypedDict
from fastapi import UploadFile
from src.utils.file_read import ChunkItem, FileExtension, FileReaderAdapter


class FileDetails(TypedDict):
    fileType: str
    bytes: bytes


# main class for the file ----------------------------------------/

class FileUtils:
    file_read_adapter: FileReaderAdapter

    def __init__(self, file_read_adapter: FileReaderAdapter):
        self.file_read_adapter = file_read_adapter

    # function for extracting the file bytes ---/
    async def extractFileBytes(self, file: UploadFile) -> bytes:
        try:
            return await file.read()
        except Exception as e:
            raise Exception(f"error has happened while extracting bytes: {str(e)}")

    # function for extracting the file extension -/
    def extractFileExtension(self, file: UploadFile) -> FileExtension:
        try:
            if file and file.filename and "." in file.filename:
                return file.filename.split(".")[-1].lower()  # type: ignore[return-value]
            raise Exception("Corrupted file or missing extension")
        except Exception as e:
            raise Exception(f"error has happened: {str(e)}")

    # function for reading the file -----------/
    async def readFile(self, file: UploadFile) -> list[ChunkItem] | str:
        try:
            # 1. extract bytes before setting strategy
            fileContent: bytes = await self.extractFileBytes(file)

            # 2. extract extension & set reader strategy
            fileExtension = self.extractFileExtension(file)
            self.file_read_adapter.setFileReaderStrategy(fileExtension)

            # 3. read the file and return chunks
            chunkDetails = self.file_read_adapter.read(fileContent)
            return chunkDetails
        except Exception as e:
            raise Exception(f"error has happened while reading the file: {str(e)}")
    
    def extractMetadata(self,chunks:list[FileChunk]):
        metaDatas=[];

        for chunk in chunks:
            metadata=chunk["metadata"];
            metaDatas.append(metadata);
        return metaDatas;

    def bytes_to_upload_file(self, file_data: str, filename: str) -> UploadFile:
        file_bytes = base64.b64decode(file_data)
        return UploadFile(file=io.BytesIO(file_bytes), filename=filename)

    def combineEmbeddingWithMetadata(self, chunks: list[FileChunk], embeddings):
        return [
            {
                "metadata": chunk,
                "sparse": embedding["sparse"],
                "dense": embedding["dense"],
            }
            for chunk, embedding in zip(chunks, embeddings)
        ]
    