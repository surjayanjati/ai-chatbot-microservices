from fastapi import APIRouter
from src.controller.admin_controller import AdminController
from src.registry.common_registry import json_utils, storage_config

admin_route = APIRouter()
admin_controller = AdminController(storage_config=storage_config, json_utils=json_utils)

admin_route.add_api_route(
    "/tools",
    admin_controller.get_tools_config,
    methods=["GET"],
    tags=["Admin"],
    summary="Get agent tools_dict config from S3",
)
admin_route.add_api_route(
    "/tools",
    admin_controller.update_tools_config,
    methods=["PUT"],
    tags=["Admin"],
    summary="Update agent tools_dict config in S3",
)
admin_route.add_api_route(
    "/settings",
    admin_controller.get_general_settings,
    methods=["GET"],
    tags=["Admin"],
    summary="Get general-settings.json from S3 or local fallback",
)
admin_route.add_api_route(
    "/settings",
    admin_controller.update_general_settings,
    methods=["PUT"],
    tags=["Admin"],
    summary="Append/update keys in general-settings.json in S3",
)
