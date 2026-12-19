from src.config.mongo_config import MongoConfig
from src.config.pg_config import PgConfig
from src.config.grpc_config import EmbeddingGrpcClient
# mongo db config registry ---------------------/

mongo_config=MongoConfig()

postgres_config=PgConfig()


embedding_grpc_config=EmbeddingGrpcClient()