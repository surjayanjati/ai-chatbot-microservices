from src.registry.common_registry import agent_utils
from src.registry.user_conversation_registry import conversation_service
from src.agents.email_agent_service import EmailAgentService
from src.agents.general_agent_service import GeneralAgentService
from src.agents.meal_agent_service import MealAgentService
from src.agents.workout_agent_service import WorkoutAgentService
from src.services.embedding_service import EmbeddingService
from src.controller.agent_websocket_controller import AgentWebSocketController

embedding_service = EmbeddingService()

general_agent_service = GeneralAgentService(ai_factory=agent_utils)
agent_services_map = {
    "meal_agent": MealAgentService(ai_factory=agent_utils),
    "workout_agent": WorkoutAgentService(ai_factory=agent_utils),
    "email_agent": EmailAgentService(ai_factory=agent_utils),
    "general": general_agent_service,
}

agent_websocket_controller = AgentWebSocketController(
    agent_service=general_agent_service,
    conversation_service=conversation_service,
    embedding_service=embedding_service,
    ai_factory=agent_utils,
    storage_config=None,
    agent_services=agent_services_map,
)
