from datetime import datetime
from typing import Any, NotRequired, TypedDict


class FileChunk(TypedDict):
    text: str
    metadata: dict[str, Any]


class SparseVector(TypedDict):
    indices: list[int]
    values: list[float]


class HybridEmbedding(TypedDict):
    sparse: SparseVector
    dense: list[float]


class CombinedEmbeddingData(TypedDict):
    metadata: FileChunk
    sparse: SparseVector
    dense: list[float]


class DocumentChunk(TypedDict):
    id: str
    user_id: str
    thread_id: NotRequired[str | None]
    content: str
    dense_embedding: list[float]
    sparse_embedding: SparseVector
    metadata: NotRequired[dict[str, Any]]
    created_at: NotRequired[datetime]
