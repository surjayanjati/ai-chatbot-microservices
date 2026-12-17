from src.utils.prompt_utils import PromptUtils


class PromptService:
    def __init__(self, prompt_utils: PromptUtils):
        self.prompt_utils = prompt_utils

    async def get_all_prompts(self) -> dict[str, str]:
        return await self.prompt_utils.get_all_prompts()

    async def get_prompt(self, agent_name: str = "general") -> str:
        return await self.prompt_utils.get_prompt(agent_name)

    async def update_prompts(self, prompts: dict[str, str]) -> str:
        return await self.prompt_utils.update_prompts(prompts)
