from fastapi import APIRouter, Depends
from src.registry.agent_registry import agent_controller, agent_websocket_controller
from src.registry.middleware_registry import leaky_bucket

agent_route = APIRouter()
router = agent_route

agent_route.add_api_route(
    '/generate',
    agent_controller.generate,
    methods=["POST"],
    tags=["Agent"],
    summary="Generate AI response with thread & Pinecone memory",
)
agent_route.add_api_route(
    '/upload',
    agent_controller.upload_file,
    methods=["POST"],
    dependencies=[Depends(leaky_bucket)],
    tags=["Files"],
    summary="Upload and chunk a file",
)
agent_route.add_api_websocket_route(
    '/ws/chat/{user_id}',
    agent_websocket_controller.handleMessage,
)
