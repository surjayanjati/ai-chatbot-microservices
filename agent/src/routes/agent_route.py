from fastapi import APIRouter
from src.registry.agent_registry import agent_controller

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
    tags=["Files"],
    summary="Upload and chunk a file",
)
