from fastapi import APIRouter
from src.registry.agent_registry import agent_websocket_controller

general_route = APIRouter()
router = general_route

general_route.add_api_websocket_route(
    "/ws/chat/{user_id}",
    agent_websocket_controller.handleMessage,
)
