from src.controller.general_controller import GeneralController
from src.registry.common_registry import (
    agent_utils,
    general_utils,
    pg_vector_utils,
    queue_config,
    storage_config,
    vector_search_utils,
)
from src.registry.file_registy import file_utils
from src.registry.user_conversation_registry import user_conversation_utils
from src.agents.email_agent_service import EmailAgentService
from src.agents.general_agent_service import GeneralAgentService
from src.agents.meal_agent_service import MealAgentService
from src.agents.workout_agent_service import WorkoutAgentService
from src.services.conversation_service import ConversationService
from src.services.embedding_service import EmbeddingService
from src.controller.agent_websocket_controller import AgentWebSocketController

conversation_service = ConversationService(
    user_conversation_utils=user_conversation_utils,
    general_utils=general_utils,
    queue_config=queue_config,
)

embedding_service = EmbeddingService(
    vector_search_utils=vector_search_utils,
    file_utils=file_utils,
    pg_vector_utils=pg_vector_utils,
)

general_agent_service = GeneralAgentService(ai_factory=agent_utils)
agent_services_map = {
    "meal_agent": MealAgentService(ai_factory=agent_utils),
    "workout_agent": WorkoutAgentService(ai_factory=agent_utils),
    "email_agent": EmailAgentService(ai_factory=agent_utils),
    "general": general_agent_service,
}

general_controller = GeneralController(
    conversation_service=conversation_service,
    embedding_service=embedding_service,
    ai_factory=agent_utils,
    storage_config=storage_config,
)

agent_websocket_controller = AgentWebSocketController(
    agent_service=general_agent_service,
    conversation_service=conversation_service,
    embedding_service=embedding_service,
    ai_factory=agent_utils,
    storage_config=storage_config,
    agent_services=agent_services_map,
)