import os
import grpc
from dotenv import load_dotenv
import embedding_pb2
import embedding_pb2_grpc

load_dotenv()


class EmbeddingGrpcClient:
    __instance = None
    channel = None
    stub = None

    def __new__(cls):
        if cls.__instance is None:
            cls.__instance = super().__new__(cls)
            cls.__instance.grpc_url = os.getenv("EMBEDDING_GRPC_URL", "127.0.0.1:50051")
        return cls.__instance

    async def init(self):
        self.channel = grpc.aio.insecure_channel(self.grpc_url)
        self.stub = embedding_pb2_grpc.EmbeddingServiceStub(self.channel)
        print(f"gRPC Embedding client connected to {self.grpc_url}")
        return self.stub

    async def generate_sparse(self, texts: list[str]) -> list[dict]:
        response = await self.stub.generateEmbedding(
            embedding_pb2.EmbeddingRequest(texts=texts)
        )
        return [
            {"indices": list(v.indices), "values": list(v.values)}
            for v in response.sparseVector
        ]

    async def generate_hybrid(self, texts: list[str]) -> list[dict]:
        response = await self.stub.generateEmbedding(
            embedding_pb2.EmbeddingRequest(texts=texts)
        )
        return [
            {
                "sparse": {"indices": list(s.indices), "values": list(s.values)},
                "dense": list(d.values),
            }
            for s, d in zip(response.sparseVector, response.denseVector)
        ]

    async def close(self):
        if self.channel:
            await self.channel.close()