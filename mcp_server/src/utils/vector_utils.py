import asyncio
from typing import Protocol
from src.config.pg_config import PgConfig, pg_config


class VectorStrategy(Protocol):
    async def execute(
        self, query_embedding: dict, user_id: str, limit: int = 5
    ) -> list[dict]: ...


class PgVectorStrategy:
    def __init__(self, db_config: PgConfig = pg_config):
        self.db_config = db_config

    async def execute(
        self, query_embedding: dict, user_id: str, limit: int = 5
    ) -> list[dict]:
        if not self.db_config.pool:
            raise RuntimeError("Postgres pool is not initialized")

        dense_str = "[" + ",".join(map(str, query_embedding["dense"])) + "]"
        sparse = query_embedding["sparse"]
        pairs = ",".join(
            f"{(idx % 999999) + 1}:{val}"
            for idx, val in zip(sparse["indices"], sparse["values"])
        )
        sparse_str = f"{{{pairs}}}/1000000"

        query = """
            WITH dense_results AS (
                SELECT id, content, metadata, created_at,
                       ROW_NUMBER() OVER (ORDER BY dense_embedding <=> %s::vector) AS rank
                FROM document_chunks
                WHERE user_id = %s
                ORDER BY dense_embedding <=> %s::vector
                LIMIT 20
            ),
            sparse_results AS (
                SELECT id, content, metadata, created_at,
                       ROW_NUMBER() OVER (ORDER BY sparse_embedding <#> %s::sparsevec) AS rank
                FROM document_chunks
                WHERE user_id = %s
                ORDER BY sparse_embedding <#> %s::sparsevec
                LIMIT 20
            )
            SELECT
                COALESCE(d.content, s.content) AS content,
                COALESCE(d.metadata, s.metadata) AS metadata,
                COALESCE(1.0 / (60 + d.rank), 0.0) + COALESCE(1.0 / (60 + s.rank), 0.0) AS score,
                COALESCE(d.created_at, s.created_at) AS created_at
            FROM dense_results d
            FULL OUTER JOIN sparse_results s ON d.id = s.id
            ORDER BY score DESC
            LIMIT %s;
        """

        def _run_query():
            for attempt in range(2):
                try:
                    with self.db_config.pool.connection() as conn:
                        with conn.cursor() as cur:
                            cur.execute(
                                query,
                                (
                                    dense_str,
                                    str(user_id),
                                    dense_str,
                                    sparse_str,
                                    str(user_id),
                                    sparse_str,
                                    limit,
                                ),
                            )
                            return cur.fetchall()
                except Exception as exc:
                    if attempt == 0 and "SSL connection has been closed" in str(exc):
                        continue
                    raise

        rows = await asyncio.to_thread(_run_query)

        return [
            {
                "content": row[0],
                "metadata": row[1],
                "score": float(row[2]),
                "created_at": str(row[3]) if row[3] else None,
            }
            for row in rows
        ]


class VectorAdapter:
    def __init__(self, strategy: VectorStrategy | None = None):
        self.strategy: VectorStrategy = strategy or PgVectorStrategy()

    def set_strategy(self, strategy: VectorStrategy) -> None:
        self.strategy = strategy

    async def execute(
        self, query_embedding: dict, user_id: str, limit: int = 5
    ) -> list[dict]:
        return await self.strategy.execute(query_embedding, user_id, limit)
