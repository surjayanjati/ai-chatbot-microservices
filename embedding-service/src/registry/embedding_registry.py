from src.utils.embedding_utils import SparseVector
from src.services.embedding_service import EmbeddingService

sparse_vector = SparseVector()
embedding_service = EmbeddingService(sparse_vector)