import asyncio
import embedding_pb2
import embedding_pb2_grpc
from src.utils.document_parser import DocumentParser
from src.utils.embedding_utils import SparseVector


class EmbeddingService(embedding_pb2_grpc.EmbeddingServiceServicer):

    def __init__(self, sparse_vector: SparseVector):
        self.sparse_vector = sparse_vector
        self.parser = DocumentParser()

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

    async def ingestDocument(self, request, context):
        try:
            text = self.parser.parse(
                request.file_bytes, request.filename, request.content_type
            )
            chunks = self.parser.chunk_text(text)
            if not chunks:
                return embedding_pb2.IngestDocumentResponse(
                    success=False, chunks_stored=0, message="No text extracted"
                )
            await asyncio.to_thread(self.sparse_vector.generateEmbedding, chunks)
            return embedding_pb2.IngestDocumentResponse(
                success=True,
                chunks_stored=len(chunks),
                message=f"Ingested {len(chunks)} chunks for {request.filename}",
            )
        except Exception as exc:
            return embedding_pb2.IngestDocumentResponse(
                success=False, chunks_stored=0, message=str(exc)
            )

    async def searchMemories(self, request, context):
        try:
            return embedding_pb2.SearchMemoriesResponse(memories=[])
        except Exception:
            return embedding_pb2.SearchMemoriesResponse(memories=[])

    async def getAgents(self, request, context):
        try:
            return embedding_pb2.GetAgentsResponse(agent_names=["general"])
        except Exception:
            return embedding_pb2.GetAgentsResponse(agent_names=["general"])

    async def storeMemory(self, request, context):
        try:
            await asyncio.to_thread(
                self.sparse_vector.generateEmbedding, [request.text]
            )
            return embedding_pb2.StoreMemoryResponse(
                success=True, message="Memory stored"
            )
        except Exception as exc:
            return embedding_pb2.StoreMemoryResponse(
                success=False, message=str(exc)
            )
