from pydantic import BaseModel
from src.services.prompt_service import PromptService


class UpdatePromptsRequest(BaseModel):
    prompts: dict[str, str]


class PromptController:
    def __init__(self, prompt_service: PromptService):
        self.prompt_service = prompt_service

    async def get_prompts(self, agent_name: str | None = None):
        try:
            if agent_name:
                prompt = await self.prompt_service.get_prompt(agent_name)
                return {"success": True, "agent_name": agent_name, "prompt": prompt}
            prompts = await self.prompt_service.get_all_prompts()
            return {"success": True, "prompts": prompts}
        except Exception as e:
            return {"success": False, "message": f"Error fetching prompts: {str(e)}"}

    async def update_prompts(self, body: UpdatePromptsRequest):
        try:
            url = await self.prompt_service.update_prompts(body.prompts)
            return {
                "success": True,
                "message": "Prompts updated in S3",
                "file_url": url,
                "prompts": body.prompts,
            }
        except Exception as e:
            return {"success": False, "message": f"Error updating prompts: {str(e)}"}
