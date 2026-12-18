from pydantic import BaseModel, Field
import json
import os
from dotenv import load_dotenv
from langchain_core.messages import trim_messages
from langchain_google_genai import ChatGoogleGenerativeAI
from langgraph.prebuilt import create_react_agent
from langfuse.langchain import CallbackHandler
from pathlib import Path
load_dotenv()

langfuse_handler = CallbackHandler()

class AgentResponse(BaseModel):
    answer:str=Field(...,description="The final asnwer to the user's prompt")
    conversation_name:str=Field(...,description="A short 3-5 word title summarizing this conversation")
    importance:int=Field(...,description="This is importance of user statement the number range is among 0 to 10")
    data: str | None = Field(
        default=None,
        description="Optional valid JSON string payload when a skill requests a specific JSON structure. Output the complete JSON string with no truncation.",
    )
class GoogleAi:
    __instance = None

    def __new__(cls):
        if cls.__instance is None:
            cls.__instance = super().__new__(cls)
        return cls.__instance

    def create_llm(self):
        try:
            gemini_key = os.getenv("GEMINI_API_KEY")
            gemini_model = os.getenv("GEMINI_MODEL")
            if not gemini_key or not gemini_model:
                raise ValueError("GEMINI_API_KEY or GEMINI_MODEL is not defined")

            return ChatGoogleGenerativeAI(
                model=gemini_model,
                api_key=gemini_key,
                temperature=0,
                thinking_budget=0,
            )
        except Exception as e:
            raise RuntimeError(f"Unable to create Gemini LLM: {e}") from e


class AiFactory:
    __instance = None

    def __new__(cls):
        if cls.__instance is None:
            cls.__instance = super().__new__(cls)
            cls.__instance.llm = None
            cls.__instance.agent = None
            cls.__instance.gemini_llm = GoogleAi()
            cls.__instance.system_prompt_path = Path(__file__).resolve().parents[2] / "prompt.txt"
        return cls.__instance

    def load_system_prompt(self) -> str:
        from src.agents.skills.skill_loader import SkillLoader

        base_prompt = self.system_prompt_path.read_text(encoding="utf-8").strip()
        skills_index = SkillLoader().get_skills_index()
        return f"{base_prompt}\n\n{skills_index}"

    def llm_factory(self, llm_type: str):
        llm_map = {
            "gemini": self.gemini_llm.create_llm,  # Store the method, not the instance
        }
        creator = llm_map.get(llm_type)
        if creator is None:
            raise ValueError(f"Unsupported LLM type: '{llm_type}'")
        return creator()

    def set_strategy(self, llm_type: str):
        try:
            self.llm = self.llm_factory(llm_type)
        except Exception as e:
            raise RuntimeError(f"Failed to set LLM strategy: {e}") from e

    @staticmethod
    def trim_history(state: dict) -> dict:
        trimmed = trim_messages(
            state["messages"],
            strategy="last",
            token_counter=len,
            max_tokens=10,
            start_on="human",
            include_system=True,
        )
        return {"llm_input_messages": trimmed}

    def create_agent(self, tools=None, checkpointer=None, interrupt_before=None):
        try:
            if self.llm is None:
                raise ValueError("Define an LLM first using set_strategy()")

            params = {
                "model": self.llm,
                "tools": tools if tools else [],
                "checkpointer": checkpointer,
                "response_format": AgentResponse,
                "prompt": self.load_system_prompt(),
                "pre_model_hook": self.trim_history,
            }
            if interrupt_before:
                params["interrupt_before"] = interrupt_before
            self.agent = create_react_agent(**params)
            return self.agent
        except Exception as e:
            raise RuntimeError(f"Error creating agent: {e}") from e

    def create_agents(
        self,
        mcp_tools: list,
        skills_tool,
        tools_dict: dict[str, list[str] | set[str]],
        checkpointer=None,
    ) -> dict:
        agents = {
            agent_name: self.create_agent(
                [t for t in mcp_tools if t.name in allowed_tools] + [skills_tool],
                checkpointer=checkpointer,
                interrupt_before=["tools"] if agent_name == "email_agent" else None,
            )
            for agent_name, allowed_tools in tools_dict.items()
        }
        agents["general"] = self.create_agent(
            [*mcp_tools, skills_tool], checkpointer=checkpointer
        )
        return agents

    @staticmethod
    def build_agent_config(conversation_id: str, user_id: str | int) -> dict:
        return {
            "configurable": {"thread_id": conversation_id},
            "callbacks": [langfuse_handler],
            "metadata": {
                "langfuse_user_id": str(user_id),
                "langfuse_session_id": conversation_id,
            },
        }

    @staticmethod
    def merge_agent_results(results: list[tuple[bool, dict]]) -> dict:
        paused_calls = [fc["tool_calls"] for _, fc in results if fc.get("paused")]
        if paused_calls:
            return {"paused": True, "tool_calls": paused_calls[0]}

        return {
            "paused": False,
            "ai_success": all(ok for ok, _ in results),
            "answer": "\n\n".join(
                fc.get("answer", "") for _, fc in results if fc.get("answer")
            ),
            "data": [fc.get("data") for _, fc in results if fc.get("data") is not None],
            "importance": max(
                (fc.get("importance", 0) for _, fc in results), default=0
            ),
            "conversation_name": next(
                (
                    fc.get("conversation_name")
                    for _, fc in results
                    if fc.get("conversation_name")
                ),
                None,
            ),
        }

    @staticmethod
    async def resolve_agent_names(
        approve: bool, prompt: str, embedding_service
    ) -> list[str]:
        if approve:
            return ["email_agent"]
        return await embedding_service.match_agent_routes(prompt or "")

    @staticmethod
    def validate_upload_request(file, user_id: str | None) -> None:
        if not user_id or not str(user_id).strip():
            raise ValueError("user_id is required")

    @staticmethod
    def extract_final_content(response: dict) -> dict:
        """Extract structured answer and conversation_name from a LangGraph agent response."""
        structured = response.get("structured_response")
        if structured is not None:
            dumped = (
                structured.model_dump()
                if isinstance(structured, BaseModel)
                else structured
                if isinstance(structured, dict)
                else None
            )
            if dumped is not None:
                if isinstance(dumped.get("data"), str):
                    try:
                        dumped["data"] = json.loads(dumped["data"])
                    except json.JSONDecodeError:
                        pass
                return dumped

        last_message = response["messages"][-1]
        if isinstance(last_message.content, list):
            text = "".join(
                block.get("text", "") for block in last_message.content if isinstance(block, dict)
            )
        else:
            text = str(last_message.content)
        return {"answer": text, "conversation_name": None}

    @staticmethod
    def generatePrompt(
        conversation_name: str | None,
        prompt: str,
        memories: list[str] | None = None,
    ) -> str:
        parts: list[str] = []
        if memories:
            memory_lines = "\n".join(f"- {m}" for m in memories)
            parts.append(f"[Known user memories:\n{memory_lines}]")
        if conversation_name:
            parts.append(f"[Existing conversation_name:{conversation_name}]")
        parts.append(f"User:{prompt}" if parts else prompt)
        return "\n".join(parts)