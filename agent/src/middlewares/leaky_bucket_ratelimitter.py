import time
from fastapi import Form, HTTPException, Request
from flexmantra_auth import RedisManager as RedisConfig


class UserLeakyBucket:
    def __init__(self, userId: str, refillTime: int, requestTime: float | None):
        self.userId = userId
        self.refillTime = refillTime
        self.userLastRequestTime = requestTime

    async def haveAccess(self) -> bool:
        if self.userLastRequestTime is None:
            return True
        return (self.userLastRequestTime + self.refillTime) < time.time()


class LeakyBucket:
    def __init__(self, redis_config: RedisConfig, refillTime: int = 5):
        self.redis_config = redis_config
        self.buckets: dict[str, UserLeakyBucket] = {}
        self.refillTime = refillTime

    async def __call__(self, request: Request, user_id: str | None = Form(None)):
        await self.checkAccess(request, user_id)

    def _evict_expired(self) -> None:
        now = time.time()
        expired = [
            uid
            for uid, b in self.buckets.items()
            if b.userLastRequestTime is None or (b.userLastRequestTime + self.refillTime) < now
        ]
        for uid in expired:
            del self.buckets[uid]

    async def checkAccess(self, request: Request, user_id: str | None = Form(None)):
        self._evict_expired()
        if not user_id:
            raise HTTPException(status_code=400, detail="User id not defined")

        redis_data = await self.redis_config.get_leaky_bucket(user_id=user_id)
        last_request_time = (
            redis_data.get("lastRequestTime")
            if isinstance(redis_data, dict)
            else None
        )

        if user_id not in self.buckets:
            self.buckets[user_id] = UserLeakyBucket(
                user_id, self.refillTime, last_request_time
            )
        else:
            self.buckets[user_id].userLastRequestTime = last_request_time

        userBucket = self.buckets[user_id]

        if await userBucket.haveAccess():
            now = time.time()
            userBucket.userLastRequestTime = now
            await self.redis_config.set_leaky_bucket(
                user_id=user_id,
                data={"lastRequestTime": now},
                ttl_seconds=self.refillTime,
            )
            return True

        raise HTTPException(
            status_code=429,
            detail=f"Too many requests. Please wait {self.refillTime} seconds.",
        )
