from src.middlewares.leaky_bucket_ratelimitter import LeakyBucket
from src.registry.common_registry import redis_config

leaky_bucket = LeakyBucket(redis_config=redis_config, refillTime=5)
