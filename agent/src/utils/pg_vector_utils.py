import json
import uuid
from src.config.pg_vector_config import PgVectorConfig
from src.interface.common_interface import CombinedEmbeddingData, DocumentChunk


class PGVectorUtils:
    def __init__(self, pg_vector_config: PgVectorConfig):
        self.pg_vector_config = pg_vector_config

    def generatePGVectorData(
        self,
        embeddingsData: list[CombinedEmbeddingData],
        thread_id: str,
        user_id: str,
    ) -> list[DocumentChunk]:
        return [
            {
                "id": str(uuid.uuid4()),
                "user_id": str(user_id),
                "thread_id": thread_id,
                "content": item["metadata"]["text"],
                "dense_embedding": item["dense"],
                "sparse_embedding": item["sparse"],
                "metadata": item["metadata"].get("metadata", {}),
            }
            for item in embeddingsData
        ]

    async def insert_chunks(self, chunks: list[DocumentChunk]) -> None:
        if not chunks:
            return
        if not self.pg_vector_config.pool:
            raise RuntimeError("PgVectorConfig pool is not initialized")

        query = """
            INSERT INTO document_chunks (
                id, user_id, thread_id, content,
                dense_embedding, sparse_embedding, metadata
            )
            VALUES (%s, %s, %s, %s, %s::vector, %s::sparsevec, %s::jsonb)
        """

        rows = []
        for chunk in chunks:
            dense_str = "[" + ",".join(map(str, chunk["dense_embedding"])) + "]"
            sparse = chunk["sparse_embedding"]
            pairs = ",".join(
                f"{(idx % 999999) + 1}:{val}"
                for idx, val in zip(sparse["indices"], sparse["values"])
            )
            sparse_str = f"{{{pairs}}}/1000000"

            rows.append((
                chunk["id"],
                chunk["user_id"],
                chunk.get("thread_id"),
                chunk["content"],
                dense_str,
                sparse_str,
                json.dumps(chunk.get("metadata", {})),
            ))

        async with self.pg_vector_config.pool.connection() as conn:
            async with conn.cursor() as cur:
                await cur.executemany(query, rows)
