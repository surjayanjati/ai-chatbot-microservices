from src.helper.message_db_helper import MessageDbHelper
from src.models.message_model import Message
from src.registry.common_registry import db_helper
from src.utils.message_utils import MessageUtils

message_db_helper = MessageDbHelper(Message, db_helper)

message_utils = MessageUtils(message_db_helper)


