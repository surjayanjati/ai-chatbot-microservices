from flexmantra_auth import StorageConfig as StorageClass
from src.utils.json_utils import JsonUtils


class AgentToolsLoader:
    def __init__(self, json_utils: JsonUtils, storage_config: StorageClass):
        self.json_utils = json_utils
        self.storage_config = storage_config

    async def load_tools_dict(self) -> dict[str, list[str]]:
        return await self.json_utils.load_from_s3_or_local(
            "config/tools_dict.json", "tools_dict.json", self.storage_config
        )

    @staticmethod
    def filter_tools(mcp_tools: list, allowed_tools: list[str] | set[str]) -> list:
        return [t for t in mcp_tools if t.name in allowed_tools]
