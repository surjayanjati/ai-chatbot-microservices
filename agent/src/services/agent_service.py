from fastapi import Request, WebSocket
from langgraph.graph.state import CompiledStateGraph
from langfuse.langchain import CallbackHandler
from src.utils.agent_utils import AiFactory

langfuse_handler = CallbackHandler()


class AgentService:
    def __init__(self, ai_factory: AiFactory):
        self.agent_utils = ai_factory

    def build_agent_config(self, conversation_id: str, user_id: str | int) -> dict:
        return {
            "configurable": {"thread_id": conversation_id},
            "callbacks": [langfuse_handler],
            "metadata": {
                "langfuse_user_id": str(user_id),
                "langfuse_session_id": conversation_id,
            },
        }

    async def invoke_agent(
        self,
        agent: CompiledStateGraph,
        conversation_name: str | None,
        prompt: str,
        memories: list,
        config: dict,
    ) -> tuple[bool, dict]:
        try:
            response = await agent.ainvoke(
                {
                    "messages": [
                        (
                            "user",
                            self.agent_utils.generatePrompt(
                                conversation_name, prompt, memories=memories
                            ),
                        )
                    ]
                },
                config=config,
            )
            return True, self.agent_utils.extract_final_content(response)
        except Exception as agent_err:
            import traceback
            traceback.print_exc()
            print(f"Agent invocation error: {repr(agent_err)}")
            return False, {
                "answer": f"Error generating AI response: {repr(agent_err)}",
                "conversation_name": None,
            }

    async def stream_agent(
        self,
        agent: CompiledStateGraph,
        conversation_name: str | None,
        prompt: str,
        memories: list,
        config: dict,
        websocket: WebSocket,
        resume: bool = False,
    ) -> tuple[bool, dict]:
        try:
            inputs = (
                None
                if resume
                else {
                    "messages": [
                        (
                            "user",
                            self.agent_utils.generatePrompt(
                                conversation_name, prompt, memories=memories
                            ),
                        )
                    ]
                }
            )
            final_output = None
            async for event in agent.astream_events(inputs, config=config, version="v2"):
                kind = event["event"]
                if kind == "on_chat_model_stream":
                    chunk = event["data"]["chunk"].content
                    if chunk:
                        await websocket.send_json({"type": "token", "content": chunk})
                elif kind == "on_tool_start":
                    await websocket.send_json({"type": "tool", "name": event["name"]})
                elif kind == "on_chain_end" and event["name"] == "LangGraph":
                    final_output = event["data"]["output"]

            state = await agent.aget_state(config)
            if state.next:
                last_msg = state.values["messages"][-1]
                return True, {
                    "paused": True,
                    "tool_calls": getattr(last_msg, "tool_calls", []),
                }

            return True, self.agent_utils.extract_final_content(final_output)
        except Exception as agent_err:
            import traceback
            traceback.print_exc()
            print(f"Agent streaming error: {repr(agent_err)}")
            return False, {
                "answer": f"Error generating AI response: {repr(agent_err)}",
                "conversation_name": None,
            }

    async def stream_generate(
        self,
        prompt: str,
        user_id: int,
        conversation_id: str,
        conversation_name: str | None,
        memories: list[str],
        websocket: WebSocket,
        agent_name: str = "general",
        resume: bool = False,
    ) -> tuple[bool, dict]:
        agents = getattr(websocket.app.state, "agents", {})
        agent: CompiledStateGraph | None = agents.get(agent_name) or getattr(
            websocket.app.state, "agent", None
        )
        if agent is None:
            agent = self.agent_utils.create_agent([])

        print(f"Using agent: {agent_name} | thread_id: {conversation_id}")
        config = self.build_agent_config(conversation_id, user_id)
        return await self.stream_agent(
            agent, conversation_name, prompt, memories, config, websocket, resume=resume
        )

    async def generate(
        self,
        prompt: str,
        user_id: int,
        conversation_id: str,
        conversation_name: str | None,
        memories: list[str],
        request: Request,
    ) -> tuple[bool, dict]:
        agent: CompiledStateGraph = getattr(request.app.state, "agent", None)
        if agent is None:
            agent = self.agent_utils.create_agent([])

        print(f"thread_id: {conversation_id}")
        config = self.build_agent_config(conversation_id, user_id)
        return await self.invoke_agent(
            agent, conversation_name, prompt, memories, config
        )
