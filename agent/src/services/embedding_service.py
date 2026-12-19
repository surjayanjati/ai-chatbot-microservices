import os
import grpc
import embedding_pb2
import embedding_pb2_grpc


class EmbeddingService:
    def __init__(self, grpc_url: str | None = None):
        default_grpc = (
            "127.0.0.1:50051"
            if os.getenv("ENVIRONMENT", "local") == "local"
            else "embedding-service:50051"
        )
        self.grpc_url = grpc_url or os.getenv("EMBEDDING_GRPC_URL", default_grpc)
        self.channel = grpc.aio.insecure_channel(self.grpc_url)
        self.stub = embedding_pb2_grpc.EmbeddingServiceStub(self.channel)

    async def search_memories(
        self, prompt: str, user_id: str | int | None, top_k: int = 5
    ) -> list[str]:
        try:
            resp = await self.stub.searchMemories(
                embedding_pb2.SearchMemoriesRequest(
                    query=prompt,
                    user_id=str(user_id) if user_id is not None else "",
                    top_k=top_k,
                )
            )
            return list(resp.memories)
        except Exception as exc:
            print(f"search_memories gRPC error: {exc}")
            return []

    async def get_agents(self, prompt: str, top_k: int = 5) -> list[str]:
        try:
            resp = await self.stub.getAgents(
                embedding_pb2.GetAgentsRequest(query=prompt, top_k=top_k)
            )
            return list(resp.agent_names) or ["general"]
        except Exception as exc:
            print(f"get_agents gRPC error: {exc}")
            return ["general"]

    async def store_text_in_pgvector(
        self, text: str, user_id: str, thread_id: str
    ) -> None:
        try:
            await self.stub.storeMemory(
                embedding_pb2.StoreMemoryRequest(
                    text=text,
                    user_id=str(user_id),
                    thread_id=str(thread_id),
                )
            )
        except Exception as exc:
            print(f"store_text_in_pgvector gRPC error: {exc}")

    async def match_agent_routes(self, prompt: str, top_k: int = 5) -> list[str]:
        return await self.get_agents(prompt, top_k=top_k)
