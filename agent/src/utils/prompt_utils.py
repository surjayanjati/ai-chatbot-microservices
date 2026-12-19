from flexmantra_auth import StorageConfig as StorageClass
from src.utils.json_utils import JsonUtils

PROMPT_S3_KEY = "config/prompts.json"
PROMPT_LOCAL_FILE = "prompts.json"


class PromptUtils:
    def __init__(self, json_utils: JsonUtils, storage_config: StorageClass):
        self.json_utils = json_utils
        self.storage_config = storage_config

    async def get_all_prompts(self) -> dict[str, str]:
        return await self.json_utils.load_from_s3_or_local(
            PROMPT_S3_KEY, PROMPT_LOCAL_FILE, self.storage_config
        )

    async def get_prompt(self, agent_name: str = "general") -> str:
        prompts = await self.get_all_prompts()
        return prompts.get(agent_name) or prompts.get("general", "")

    async def update_prompts(self, prompts: dict[str, str]) -> str:
        self.json_utils.write_json(PROMPT_LOCAL_FILE, prompts)
        return await self.storage_config.put_json(PROMPT_S3_KEY, prompts)
