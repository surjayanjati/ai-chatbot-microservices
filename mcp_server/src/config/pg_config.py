import os
from dotenv import load_dotenv
from psycopg_pool import ConnectionPool

load_dotenv()


class PgConfig:
    __instance = None
    pool: ConnectionPool | None = None

    def __new__(cls):
        if cls.__instance is None:
            cls.__instance = super().__new__(cls)
            raw_url = os.getenv("POSTGRES_URI") or os.getenv("DATABASE_URL") or ""
            raw_url = raw_url.replace("postgresql+asyncpg://", "postgresql://", 1)
            raw_url = raw_url.replace("ssl=require", "sslmode=require")
            cls.__instance.db_url = raw_url
        return cls.__instance

    async def init(self):
        if not self.db_url:
            raise ValueError("POSTGRES_URI or DATABASE_URL is not set")
        self.pool = ConnectionPool(
            conninfo=self.db_url,
            min_size=1,
            max_size=10,
            timeout=10,
            kwargs={"autocommit": True, "prepare_threshold": 0},
        )
        print("Postgres pool connected")
        return self.pool

    async def close(self):
        if self.pool:
            self.pool.close()


pg_config = PgConfig()
