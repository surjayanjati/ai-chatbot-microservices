import json
import os
import redis.asyncio as redis
from dotenv import load_dotenv

load_dotenv()


class RedisConfig:
    __instance = None
    client: redis.Redis | None = None

    def __new__(cls):
        if cls.__instance is None:
            cls.__instance = super().__new__(cls)
            cls.__instance.redis_url = os.getenv("REDIS_URL", "")
        return cls.__instance

    async def init(self):
        if not self.redis_url:
            raise ValueError("REDIS_URL is not defined")
        self.client = redis.from_url(self.redis_url, decode_responses=True)
        await self.client.ping()
        print("Redis connected successfully")
        return self.client

    async def get_leaky_bucket(self, user_id: str) -> dict | None:
        if not self.client:
            return None
        raw = await self.client.get(f"{user_id}_leaky")
        if not raw:
            return None
        return json.loads(raw)

    async def set_leaky_bucket(
        self, user_id: str, data: dict, ttl_seconds: int = 5
    ) -> None:
        if not self.client:
            return
        await self.client.set(f"{user_id}_leaky", json.dumps(data), ex=ttl_seconds)

    async def close(self):
        if self.client:
            await self.client.aclose()