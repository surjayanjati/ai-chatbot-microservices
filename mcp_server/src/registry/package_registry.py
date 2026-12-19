import os
from dotenv import load_dotenv
from flexmantra_auth import MongoConfig, PineconeConfig

load_dotenv()

mongo_uri = os.getenv("MONGO_URI", "")
mongo_db_name = os.getenv("MONGO_DB_NAME") or None
mongo_config = MongoConfig(mongo_uri, db_name=mongo_db_name) if mongo_uri else None

pinecone_api_key = os.getenv("PINECONE_API_KEY", "")
pinecone_index_name = os.getenv("PINECONE_INDEX_NAME", "")
pinecone_config = (
    PineconeConfig(pinecone_api_key, pinecone_index_name)
    if pinecone_api_key and pinecone_index_name
    else None
)
