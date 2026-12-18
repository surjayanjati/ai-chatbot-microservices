import uuid
from fastapi import UploadFile
from src.interface.common_interface import (
    CombinedEmbeddingData,
    DocumentChunk,
    FileChunk,
    HybridEmbedding,
)
from src.utils.file_utils import FileUtils
from src.utils.vector_utils import PGVectorUtils, VectorSearchUtils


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

    async def store_text_in_pgvector(
        self, text: str, user_id: str, thread_id: str
    ) -> None:
        if not text or not text.strip():
            return
        try:
            embeddings = await self.vector_search_utils.embedding_utils.generate_hybrid(
                [text]
            )
            if not embeddings:
                return
            chunk: FileChunk = {"text": text, "metadata": {"source": "chat"}}
            combined = self.file_utils.combineEmbeddingWithMetadata([chunk], embeddings)
            pg_vector_data = self.pg_vector_utils.generatePGVectorData(
                combined, thread_id, user_id
            )
            await self.store_embeddings(pg_vector_data)
        except Exception as e:
            print(f"Background pgvector store error: {e}")

    async def add_agent_route(
        self,
        keyword: str,
        agent_name: str,
        namespace: str = "agentRouter",
        threshold: float = 0.9,
    ) -> dict:
        hybrid_vectors = await self.vector_search_utils.embedding_utils.generate_hybrid(
            [keyword]
        )
        if not hybrid_vectors:
            raise ValueError("Failed to generate embedding for keyword")

        vec = hybrid_vectors[0]
        matches = await self.vector_search_utils.pinecone_config.query_memories(
            namespace=namespace,
            dense_vector=vec["dense"],
            sparse_vector=vec["sparse"],
            top_k=1,
        )
        if matches and matches[0].get("score", 0) > threshold:
            return {
                "success": False,
                "message": "This embedding already exists",
                "score": matches[0]["score"],
            }

        record = {
            "id": str(uuid.uuid4()),
            "values": vec["dense"],
            "sparse_values": vec["sparse"],
            "metadata": {"keyword": keyword, "agent_name": agent_name, "text": keyword},
        }
        await self.vector_search_utils.pinecone_config.upsert_memories(
            vectors=[record],
            namespace=namespace,
        )
        return {
            "success": True,
            "message": "Agent route stored",
            "keyword": keyword,
            "agent_name": agent_name,
        }

    async def match_agent_route(
        self,
        query: str,
        namespace: str = "agentRouter",
        threshold: float = 0.45,
    ) -> dict:
        hybrid_vectors = await self.vector_search_utils.embedding_utils.generate_hybrid(
            [query]
        )
        if not hybrid_vectors:
            return {"agent_name": "general", "score": 0.0}

        vec = hybrid_vectors[0]
        matches = await self.vector_search_utils.pinecone_config.query_memories(
            namespace=namespace,
            dense_vector=vec["dense"],
            sparse_vector=vec["sparse"],
            top_k=1,
        )
        if not matches or matches[0].get("score", 0) < threshold:
            return {
                "agent_name": "general",
                "score": matches[0].get("score", 0.0) if matches else 0.0,
            }

        top = matches[0]
        return {
            "agent_name": top.get("metadata", {}).get("agent_name", "general"),
            "keyword": top.get("metadata", {}).get("keyword"),
            "score": top.get("score", 0.0),
        }

    async def match_agent_routes(
        self,
        query: str,
        namespace: str = "agentRouter",
        top_k: int = 5,
        threshold: float = 0.45,
    ) -> list[str]:
        hybrid_vectors = await self.vector_search_utils.embedding_utils.generate_hybrid(
            [query]
        )
        if not hybrid_vectors:
            return ["general"]

        vec = hybrid_vectors[0]
        matches = await self.vector_search_utils.pinecone_config.query_memories(
            namespace=namespace,
            dense_vector=vec["dense"],
            sparse_vector=vec["sparse"],
            top_k=top_k,
        )
        agents: list[str] = []
        for m in matches:
            if m.get("score", 0) >= threshold:
                name = m.get("metadata", {}).get("agent_name")
                if name and name not in agents:
                    agents.append(name)
        return agents if agents else ["general"]

    async def search(
        self,
        query: str,
        namespace: str = "agentRouter",
        top_k: int = 1,
    ) -> list[dict]:
        hybrid_vectors = await self.vector_search_utils.embedding_utils.generate_hybrid(
            [query]
        )
        if not hybrid_vectors:
            return []
        vec = hybrid_vectors[0]
        return await self.vector_search_utils.pinecone_config.query_memories(
            namespace=namespace,
            dense_vector=vec["dense"],
            sparse_vector=vec["sparse"],
            top_k=top_k,
        )

    async def list_agent_routes(self, namespace: str = "agentRouter") -> list[dict]:
        index = self.vector_search_utils.pinecone_config.index
        if index is None:
            raise RuntimeError("Pinecone index is not initialized")

        ids: list[str] = []
        for id_batch in index.list(namespace=namespace):
            ids.extend(id_batch)

        if not ids:
            return []

        fetched = index.fetch(ids=ids, namespace=namespace)
        vectors = fetched.get("vectors", {}) if isinstance(fetched, dict) else getattr(fetched, "vectors", {})
        return [
            {
                "id": vid,
                "keyword": (v.get("metadata") if isinstance(v, dict) else getattr(v, "metadata", {})).get("keyword"),
                "agent_name": (v.get("metadata") if isinstance(v, dict) else getattr(v, "metadata", {})).get("agent_name"),
            }
            for vid, v in vectors.items()
        ]
