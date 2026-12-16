import asyncio
import os
import grpc
from dotenv import load_dotenv
import embedding_pb2_grpc
from src.registry.embedding_registry import sparse_vector, embedding_service
load_dotenv()


# server starting code ------------------------------------------/
async def serve():

    # loding the sparse vector ----------.
    sparse_vector.init()

    server = grpc.aio.server()
    embedding_pb2_grpc.add_EmbeddingServiceServicer_to_server(embedding_service, server)

    port = os.getenv("GRPC_PORT", "50051")
    server.add_insecure_port(f"[::]:{port}")
    print(f"gRPC Embedding Server running on port {port}...")
    await server.start()
    await server.wait_for_termination()


if __name__ == "__main__":
    asyncio.run(serve())