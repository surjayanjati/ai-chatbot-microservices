import os
from dotenv import load_dotenv
from flexmantra_auth import (
    AuthMiddleware,
    CookieManager,
    LeakyBucketLimiter,
    MongoConfig,
    MongoUserLookup,
    QueueMap,
    RabbitMQConfig,
    RedisManager,
    TokenManager,
)

load_dotenv()

# Environment Variables --------------------------------------------------------
ACCESS_SECRET = os.getenv("JWT_ACCESS_SECRET", "")
REFRESH_SECRET = os.getenv("JWT_REFRESH_SECRET", "")
MONGO_URI = os.getenv("MONGO_URI", "")
MONGO_DB_NAME = os.getenv("MONGO_DB_NAME") or None
AWS_REGION = os.getenv("AWS_REGION", "ap-southeast-2")
RABBITMQ_URL = os.getenv("RABBITMQ_URL", "")
REDIS_URL = os.getenv("REDIS_URL", "")

# JWT & Cookie Management ------------------------------------------------------
token_manager = TokenManager(
    access_secret=ACCESS_SECRET,
    refresh_secret=REFRESH_SECRET,
)
cookie_manager = CookieManager(
    http_only=True,
    same_site="lax",
)

# MongoDB & RabbitMQ Configs ---------------------------------------------------
mongo_config = MongoConfig(MONGO_URI, db_name=MONGO_DB_NAME) if MONGO_URI else None
rabbitmq_config = RabbitMQConfig(RABBITMQ_URL) if RABBITMQ_URL else None
queue_map = QueueMap()

# Auth Middleware (with MongoDB user lookup) -----------------------------------
auth_middleware = AuthMiddleware(
    token_manager=token_manager,
    cookie_manager=cookie_manager,
    user_lookup=MongoUserLookup(MONGO_URI) if MONGO_URI else None,
)

# Redis & Leaky-Bucket Rate Limiter --------------------------------------------
redis_manager = RedisManager(REDIS_URL) if REDIS_URL else None
leaky_bucket = (
    LeakyBucketLimiter(redis_manager, capacity=10, leak_rate_per_sec=1.0)
    if redis_manager
    else None
)
