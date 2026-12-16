from fastapi import BackgroundTasks, UploadFile
from src.interface.common_interface import (
    CombinedEmbeddingData,
    DocumentChunk,
    FileChunk,
    HybridEmbedding,
)
from src.utils.file_utils import FileUtils
from src.utils.pg_vector_utils import PGVectorUtils
from src.utils.vector_utils import VectorSearchUtils


class EmbeddingService:
    def __init__(
        self,
        vector_search_utils: VectorSearchUtils,
        file_utils: FileUtils,
        pg_vector_utils: PGVectorUtils,
    ):
        self.vector_search_utils = vector_search_utils
        self.file_utils = file_utils
        self.pg_vector_utils = pg_vector_utils

    async def search_memories(self, prompt: str, user_id: str | int | None) -> list[str]:
        memories = await self.vector_search_utils.search_memories(
            prompt, str(user_id) if user_id is not None else None
        )
        if memories:
            print(f"Found {len(memories)} memories for user {user_id}")
        return memories

    def schedule_memory_storing(
        self,
        background_tasks: BackgroundTasks,
        final_content: dict,
        user_id: str | int,
        prompt: str,
    ) -> None:
        self.vector_search_utils.schedule_embedding_storing(
            background_tasks,
            final_content,
            str(user_id),
            prompt,
        )

    async def file_to_embedding_handler(
        self,
        file: UploadFile,
        user_id: str,
        thread_id: str,
    ) -> list[DocumentChunk]:
        chunks: list[FileChunk] = await self.file_utils.readFile(file)
        texts = [chunk["text"] for chunk in chunks if chunk.get("text")]
        embeddings: list[HybridEmbedding] = (
            await self.vector_search_utils.embedding_utils.generate_hybrid(texts)
            if texts
            else []
        )
        embeddingData: list[CombinedEmbeddingData] = (
            self.file_utils.combineEmbeddingWithMetadata(chunks, embeddings)
        )
        return self.pg_vector_utils.generatePGVectorData(
            embeddingData, thread_id, user_id
        )

    async def store_embeddings(self, pg_vector_data: list[DocumentChunk]) -> None:
        await self.pg_vector_utils.insert_chunks(pg_vector_data)
