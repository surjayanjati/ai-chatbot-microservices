from src.config.grpc_config import EmbeddingGrpcClient
from src.utils.vector_utils import VectorAdapter


class EmbeddingUtils:
    def __init__(
        self,
        grpc_client: EmbeddingGrpcClient | None = None,
        vector_adapter: VectorAdapter | None = None,
    ):
        self.grpc_client = grpc_client or EmbeddingGrpcClient()
        self.vector_adapter = vector_adapter or VectorAdapter()

    async def search_documents(
        self, query: str, user_id: str, limit: int = 5
    ) -> list[dict]:
        embeddings = await self.grpc_client.generate_hybrid_embedding([query])
        if not embeddings:
            return []
        return await self.vector_adapter.execute(embeddings[0], user_id, limit)
