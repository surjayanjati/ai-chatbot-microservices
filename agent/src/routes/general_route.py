from fastapi import APIRouter, Depends
from src.registry.agent_registry import agent_websocket_controller, general_controller
from src.registry.user_package_registry import leaky_bucket

general_route = APIRouter()
router = general_route

general_route.add_api_route(
    "/upload",
    general_controller.upload_file,
    methods=["POST"],
    dependencies=[Depends(leaky_bucket)],
    tags=["Files"],
    summary="Upload file, store embeddings in pgvector, and upload to S3 in parallel",
)
general_route.add_api_route(
    "/router/add",
    general_controller.add_route,
    methods=["POST"],
    tags=["Router"],
    summary="Add keyword(s)-to-agent route(s) in Pinecone (skips if score > 0.9)",
)
general_route.add_api_route(
    "/router",
    general_controller.get_routes,
    methods=["GET"],
    tags=["Router"],
    summary="List all agent routes stored in Pinecone",
)
general_route.add_api_websocket_route(
    "/ws/chat/{user_id}",
    
    agent_websocket_controller.handleMessage,
)
