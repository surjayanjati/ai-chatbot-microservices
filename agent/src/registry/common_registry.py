from src.utils.agent_utils import AiFactory
from src.utils.memorysaver import MemorySaver
from src.registry.user_package_registry import (
    mongo_config,
    pinecone_config,
    queue_config,
    redis_manager as redis_config,
    storage_config,
)
from src.helper.db_helper import DbHelper

from src.utils.general_utils import GeneralUtils
from src.utils.embedding_client_utils import EmbeddingGrpcClient

from src.config.pg_vector_config import PgVectorConfig



from src.agents.skills.skill_loader import SkillLoader
from src.utils.json_utils import JsonUtils
from src.utils.prompt_utils import PromptUtils
from src.services.prompt_service import PromptService
from src.utils.vector_utils import PGVectorUtils, VectorSearchUtils

agent_utils = AiFactory()

memory_saver = MemorySaver()

# mongo_config imported from user_package_registry

db_helper = DbHelper()


general_utils=GeneralUtils()

embedding_utils = EmbeddingGrpcClient()

# pinecone_config imported from user_package_registry

pg_vector_config = PgVectorConfig()

# queue_config, redis_config, storage_config imported from user_package_registry

skills_utils = SkillLoader()

json_utils = JsonUtils()

prompt_utils = PromptUtils(json_utils=json_utils, storage_config=storage_config)

prompt_service = PromptService(prompt_utils=prompt_utils)

pg_vector_utils = PGVectorUtils(pg_vector_config)

vector_search_utils = VectorSearchUtils(embedding_utils, pinecone_config)

