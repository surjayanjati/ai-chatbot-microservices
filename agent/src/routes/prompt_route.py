from fastapi import APIRouter
from src.controller.prompt_controller import PromptController
from src.registry.common_registry import prompt_service

prompt_route = APIRouter()
prompt_controller = PromptController(prompt_service=prompt_service)

prompt_route.add_api_route(
    "/",
    prompt_controller.get_prompts,
    methods=["GET"],
    tags=["Prompts"],
    summary="Get all agent prompts or a specific agent prompt",
)
prompt_route.add_api_route(
    "/",
    prompt_controller.update_prompts,
    methods=["PUT"],
    tags=["Prompts"],
    summary="Update agent prompts in S3 and local fallback",
)
