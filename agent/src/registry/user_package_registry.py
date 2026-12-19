import os
from dotenv import load_dotenv
from flexmantra_auth import (
    AuthMiddleware,
    CookieManager,
    LeakyBucketLimiter,
    MongoConfig,
    MongoUserLookup,
    PineconeConfig,
    QueueConfig,
    RedisManager,
    StorageConfig,
    TokenManager,
)

load_dotenv()

# Environment Variables --------------------------------------------------------
ACCESS_SECRET = os.getenv("JWT_ACCESS_SECRET", "")
REFRESH_SECRET = os.getenv("JWT_REFRESH_SECRET", "")
MONGO_URI = os.getenv("MONGO_URI", "")
MONGO_DB_NAME = os.getenv("MONGO_DB_NAME") or None
PINECONE_API_KEY = os.getenv("PINECONE_API_KEY", "")
PINECONE_INDEX_NAME = os.getenv("PINECONE_INDEX_NAME", "")
AWS_REGION = os.getenv("AWS_REGION", "ap-southeast-2")
S3_BUCKET_NAME = os.getenv("S3_BUCKET_NAME", "")
SQS_QUEUE_URL = os.getenv("SQS_QUEUE_URL", "")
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

# MongoDB & Pinecone Configs ---------------------------------------------------
mongo_config = MongoConfig(MONGO_URI, db_name=MONGO_DB_NAME) if MONGO_URI else None
pinecone_config = (
    PineconeConfig(PINECONE_API_KEY, PINECONE_INDEX_NAME)
    if PINECONE_API_KEY and PINECONE_INDEX_NAME
    else None
)

# AWS S3 Storage & SQS Queue Configs -------------------------------------------
storage_config = StorageConfig(S3_BUCKET_NAME, region=AWS_REGION) if S3_BUCKET_NAME else None
queue_config = QueueConfig(SQS_QUEUE_URL, region=AWS_REGION) if SQS_QUEUE_URL else None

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
