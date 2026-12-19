from src.helper.user_conversation_db_helper import UserConversationDbHelper
from src.models.user_conversation_model import UserConversationModel
from src.registry.common_registry import db_helper
from src.utils.user_conversation_utils import UserConversationUtils
user_conversation_db_helper = UserConversationDbHelper(UserConversationModel, db_helper)

user_conversation_utils=UserConversationUtils(user_conversation_db_helper)

from src.registry.common_registry import general_utils
from src.registry.user_package_registry import queue_map, rabbitmq_config
from src.services.conversation_service import ConversationService

conversation_service = ConversationService(
    user_conversation_utils=user_conversation_utils,
    general_utils=general_utils,
    rabbitmq_config=rabbitmq_config,
    queue_map=queue_map,
)
