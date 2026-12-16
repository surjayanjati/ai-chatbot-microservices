import os
from dotenv import load_dotenv
from psycopg_pool import AsyncConnectionPool
from contextlib import AsyncExitStack
from langgraph.checkpoint.postgres.aio import AsyncPostgresSaver

load_dotenv()


class MemorySaver:
    __instance = None
    db_url = None
    checkpointer = None
    stack = None

    def __new__(cls):
        if cls.__instance is None:
            cls.__instance = super().__new__(cls)
            raw_url = os.getenv("POSTGRES_URI") or os.getenv("DATABASE_URL") or ""
            # Normalize SQLAlchemy/asyncpg URI format for psycopg3
            raw_url = raw_url.replace("postgresql+asyncpg://", "postgresql://", 1)
            raw_url = raw_url.replace("ssl=require", "sslmode=require")
            cls.__instance.db_url = raw_url
            cls.__instance.stack = AsyncExitStack()
        return cls.__instance

    async def init(self):
        if not self.db_url:
            raise ValueError("POSTGRES_URI or DATABASE_URL is not set")
        try:
            pool = await self.stack.enter_async_context(
                AsyncConnectionPool(
                    conninfo=self.db_url,
                    min_size=0,
                    max_size=20,
                    timeout=10,
                    max_idle=60,
                    max_lifetime=300,
                    check=AsyncConnectionPool.check_connection,
                    kwargs={
                        "autocommit": True,
                        "prepare_threshold": 0,
                        "keepalives": 1,
                        "keepalives_idle": 30,
                        "keepalives_interval": 10,
                        "keepalives_count": 5,
                    },
                )
            )
            self.pool = pool
            self.checkpointer = AsyncPostgresSaver(pool)
            await self.checkpointer.setup()
            return self.checkpointer
        except Exception:
            await self.close()
            self.stack = AsyncExitStack()
            raise

    async def close(self):
        if self.stack:
            await self.stack.aclose()

    