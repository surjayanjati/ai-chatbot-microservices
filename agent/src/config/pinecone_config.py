import asyncio
import os
from dotenv import load_dotenv
from pinecone import Pinecone, ServerlessSpec

load_dotenv()


# main class for the pinecone connection ---------------------------------/
class PineconeConfig:
    __instance = None
    api_key = None
    index_name = None
    cloud = None
    region = None
    pc = None
    index = None

    def __new__(cls):
        if cls.__instance is None:
            cls.__instance = super().__new__(cls)
            cls.__instance.api_key = os.getenv("PINECONE_API_KEY")
            cls.__instance.index_name = os.getenv("PINECONE_INDEX_NAME", "agent-memory")
            cls.__instance.cloud = os.getenv("PINECONE_CLOUD", "aws")
            cls.__instance.region = os.getenv("PINECONE_REGION", "us-east-1")
        return cls.__instance

    async def init(self):
        if not self.api_key:
            raise ValueError("PINECONE_API_KEY is not set")

        def _connect():
            self.pc = Pinecone(api_key=self.api_key)
            if not self.pc.has_index(self.index_name):
                self.pc.create_index(
                    name=self.index_name,
                    vector_type="sparse",
                    metric="dotproduct",
                    spec=ServerlessSpec(cloud=self.cloud, region=self.region),
                )
            self.index = self.pc.Index(self.index_name)
            return self.index

        return await asyncio.to_thread(_connect)

    async def upsert_memories(self, vectors: list[dict], namespace: str):
        if self.index is None:
            raise RuntimeError("Pinecone index is not initialized")
        return await asyncio.to_thread(
            self.index.upsert,
            vectors=vectors,
            namespace=namespace,
        )

    async def query_memories(
        self,
        namespace: str,
        sparse_vector: dict | None = None,
        dense_vector: list[float] | None = None,
        top_k: int = 5,
    ) -> list[dict]:
        if self.index is None:
            raise RuntimeError("Pinecone index is not initialized")

        query_kwargs: dict = {
            "namespace": namespace,
            "top_k": top_k,
            "include_metadata": True,
        }
        if sparse_vector is not None:
            query_kwargs["sparse_vector"] = sparse_vector
        if dense_vector is not None:
            query_kwargs["vector"] = dense_vector

        res = await asyncio.to_thread(self.index.query, **query_kwargs)
        matches = getattr(res, "matches", None) or res.get("matches", [])
        return [
            {
                "id": getattr(m, "id", None) or m.get("id"),
                "score": getattr(m, "score", None) or m.get("score"),
                "metadata": getattr(m, "metadata", None) or m.get("metadata", {}),
            }
            for m in matches
        ]
