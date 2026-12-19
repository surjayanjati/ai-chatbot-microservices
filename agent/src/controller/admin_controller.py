from pydantic import BaseModel
from flexmantra_auth import StorageConfig as StorageClass
from src.utils.json_utils import JsonUtils

TOOLS_CONFIG_KEY = "config/tools_dict.json"
TOOLS_LOCAL_FILE = "tools_dict.json"
SETTINGS_S3_KEY = "config/general-settings.json"
SETTINGS_LOCAL_FILE = "general_settings.json"


class UpdateToolsDictRequest(BaseModel):
    tools_dict: dict[str, list[str]]


class AdminController:
    def __init__(self, storage_config: StorageClass, json_utils: JsonUtils):
        self.storage_config = storage_config
        self.json_utils = json_utils

    async def get_tools_config(self):
        try:
            data = await self.json_utils.load_from_s3_or_local(
                TOOLS_CONFIG_KEY, TOOLS_LOCAL_FILE, self.storage_config
            )
            return {"success": True, "tools_dict": data}
        except Exception as e:
            return {"success": False, "message": f"Error reading tools config: {str(e)}"}

    async def update_tools_config(self, body: UpdateToolsDictRequest):
        try:
            self.json_utils.write_json(TOOLS_LOCAL_FILE, body.tools_dict)
            url = await self.storage_config.put_json(TOOLS_CONFIG_KEY, body.tools_dict)
            return {
                "success": True,
                "message": "Tools config updated in S3",
                "file_url": url,
                "tools_dict": body.tools_dict,
            }
        except Exception as e:
            return {"success": False, "message": f"Error updating tools config: {str(e)}"}

    async def get_general_settings(self):
        try:
            data = await self.json_utils.load_from_s3_or_local(
                SETTINGS_S3_KEY, SETTINGS_LOCAL_FILE, self.storage_config
            )
            return {"success": True, "settings": data}
        except Exception as e:
            return {"success": False, "message": f"Error reading settings: {str(e)}"}

    async def update_general_settings(self, body: dict):
        try:
            existing = await self.json_utils.load_from_s3_or_local(
                SETTINGS_S3_KEY, SETTINGS_LOCAL_FILE, self.storage_config
            )
            merged = {**(existing or {}), **body}
            self.json_utils.write_json(SETTINGS_LOCAL_FILE, merged)
            url = await self.storage_config.put_json(SETTINGS_S3_KEY, merged)
            return {
                "success": True,
                "message": "General settings updated in S3",
                "file_url": url,
                "settings": merged,
            }
        except Exception as e:
            return {"success": False, "message": f"Error updating settings: {str(e)}"}
