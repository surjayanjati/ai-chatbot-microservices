import asyncio
import embedding_pb2
import embedding_pb2_grpc
from src.utils.embedding_utils import SparseVector


class EmbeddingService(embedding_pb2_grpc.EmbeddingServiceServicer):

    def __init__(self, sparse_vector: SparseVector):
        self.sparse_vector = sparse_vector

    async def generateEmbedding(self, request, context):
        try:
            texts = list(request.texts)
            if not texts:
                return embedding_pb2.EmbeddingResponse(sparseVector=[])

            # generating the vectors without blocking the async event loop --/
            vectors = await asyncio.to_thread(self.sparse_vector.generate_embedding, texts)

            sparse_list = [
                embedding_pb2.SparseEmbedding(
                    indices=v["sparse"]["indices"],
                    values=v["sparse"]["values"],
                )
                for v in vectors
            ]
            dense_list = [
                embedding_pb2.DenseEmbedding(values=v["dense"])
                for v in vectors
            ]
            return embedding_pb2.EmbeddingResponse(
                sparseVector=sparse_list,
                denseVector=dense_list,
            )
        except Exception as e:
            print(f"Embedding error: {e}")
            return embedding_pb2.EmbeddingResponse(sparseVector=[], denseVector=[])