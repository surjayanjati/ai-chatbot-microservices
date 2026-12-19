from src.utils.agent_utils import AiFactory
from src.utils.memorysaver import MemorySaver
from src.registry.user_package_registry import mongo_config
from src.helper.db_helper import DbHelper

from src.utils.general_utils import GeneralUtils
from src.utils.embedding_client_utils import EmbeddingGrpcClient
from src.config.pinecone_config import PineconeConfig
from src.config.pg_vector_config import PgVectorConfig
from src.config.queue_config import QueueConfig
from src.config.redis_config import RedisConfig
from src.config.storage_config import StorageClass
from src.agents.skills.skill_loader import SkillLoader
from src.utils.json_utils import JsonUtils
from src.utils.prompt_utils import PromptUtils
from src.services.prompt_service import PromptService
from src.utils.vector_utils import PGVectorUtils, VectorSearchUtils
from src.config.redis_config import RedisConfig
agent_utils = AiFactory()

memory_saver = MemorySaver()

# mongo_config imported from user_package_registry

db_helper = DbHelper()


general_utils=GeneralUtils()

embedding_utils = EmbeddingGrpcClient()

pinecone_config = PineconeConfig()

pg_vector_config = PgVectorConfig()

queue_config = QueueConfig()

redis_config = RedisConfig()

storage_config = StorageClass()

skills_utils = SkillLoader()

json_utils = JsonUtils()

prompt_utils = PromptUtils(json_utils=json_utils, storage_config=storage_config)

prompt_service = PromptService(prompt_utils=prompt_utils)

pg_vector_utils = PGVectorUtils(pg_vector_config)

vector_search_utils = VectorSearchUtils(embedding_utils, pinecone_config)

redis_config=RedisConfig()