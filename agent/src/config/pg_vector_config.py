class PgVectorConfig:
    def __init__(self, pool=None):
        self.pool = pool

    async def init(self, pool):
        self.pool = pool
        await self.enable_extension()
        await self.init_table()
        await self.init_indexes()
        print("Pg vector connected")

    async def enable_extension(self):
        async with self.pool.connection() as conn:
            await conn.execute("CREATE EXTENSION IF NOT EXISTS vector;")

    async def init_table(self):
        async with self.pool.connection() as conn:
            await conn.execute("""
                CREATE TABLE IF NOT EXISTS document_chunks (
                    id UUID PRIMARY KEY,
                    user_id TEXT NOT NULL,
                    thread_id TEXT,
                    content TEXT NOT NULL,
                    dense_embedding vector(384),
                    sparse_embedding sparsevec(1000000),
                    metadata JSONB DEFAULT '{}'::jsonb,
                    created_at TIMESTAMPTZ DEFAULT NOW()
                );
            """)

    async def init_indexes(self):
        async with self.pool.connection() as conn:
            await conn.execute("""
                CREATE INDEX IF NOT EXISTS idx_chunks_dense_hnsw
                ON document_chunks USING hnsw (dense_embedding vector_cosine_ops);
            """)
            await conn.execute("""
                CREATE INDEX IF NOT EXISTS idx_chunks_sparse_hnsw
                ON document_chunks USING hnsw (sparse_embedding sparsevec_ip_ops);
            """)
            await conn.execute("""
                CREATE INDEX IF NOT EXISTS idx_chunks_user_thread
                ON document_chunks (user_id, thread_id);
            """)