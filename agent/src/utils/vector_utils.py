import uuid
from fastapi import BackgroundTasks
from src.config.pinecone_config import PineconeConfig
from src.utils.embedding_client_utils import EmbeddingGrpcClient


class VectorSearchUtils:
    """Handles Pinecone hybrid vector storage (background) and semantic + sparse memory search."""

    def __init__(self, embedding_utils: EmbeddingGrpcClient, pinecone_config: PineconeConfig):
        self.embedding_utils = embedding_utils
        self.pinecone_config = pinecone_config

    async def getEmbeddingAndStoreIntoPinecone(self, texts: list[str], user_id: str):
        if not texts:
            return None
        hybrid_vectors = await self.embedding_utils.generate_hybrid(texts)
        records = [
            {
                "id": str(uuid.uuid4()),
                "values": item["dense"],
                "sparse_values": item["sparse"],
                "metadata": {"text": text, "user_id": str(user_id)},
            }
            for text, item in zip(texts, hybrid_vectors)
        ]
        if not records:
            raise RuntimeError(
                f"Embedding service returned {len(hybrid_vectors)} hybrid vectors for {len(texts)} texts. "
                "Make sure embedding-service was restarted with the latest code!"
            )
        return await self.pinecone_config.upsert_memories(records, namespace=str(user_id))

    async def runBackgroundEmbeddingStoring(
        self,
        final_content: dict,
        user_id: str = "default",
        user_prompt: str = "",
    ):
        try:
            memories = final_content.get("memories")
            if isinstance(memories, list):
                texts = [
                    m["fact"]
                    for m in memories
                    if isinstance(m, dict) and m.get("importance", 0) >= 7 and m.get("fact")
                ]
            elif final_content.get("importance", 0) >= 7:
                text = user_prompt or final_content.get("answer", "")
                texts = [text] if text else []
            else:
                texts = []

            if not texts:
                return
            await self.getEmbeddingAndStoreIntoPinecone(texts, user_id)
            print(f"Stored {len(texts)} memory embeddings in Pinecone for user {user_id}")
        except Exception as e:
            print(f"Unable to store the embedding: {e}")

    def schedule_embedding_storing(
        self,
        background_tasks: BackgroundTasks,
        final_content: dict,
        user_id: str = "default",
        user_prompt: str = "",
    ):
        """Schedule Pinecone memory embedding storage to run after the HTTP response."""
        background_tasks.add_task(
            self.runBackgroundEmbeddingStoring,
            final_content,
            str(user_id),
            user_prompt,
        )

    async def search_memories(
        self,
        query: str,
        user_id: str | None,
        top_k: int = 5,
        min_score: float = 0.3,
    ) -> list[str]:
        """Embed the query via gRPC and fetch relevant long-term memories from Pinecone."""
        if not query or user_id is None:
            return []
        try:
            hybrid_vectors = await self.embedding_utils.generate_hybrid([query])
            if not hybrid_vectors:
                return []

            vec = hybrid_vectors[0]
            matches = await self.pinecone_config.query_memories(
                namespace=str(user_id),
                dense_vector=vec["dense"],
                sparse_vector=vec["sparse"],
                top_k=top_k,
            )

            seen: set[str] = set()
            results: list[str] = []
            for m in matches:
                score = m.get("score") or 0.0
                text = (m.get("metadata") or {}).get("text")
                if score >= min_score and text and text not in seen:
                    seen.add(text)
                    results.append(text)
            return results
        except Exception as e:
            print(f"Warning: memory search failed: {e}")
            return []
