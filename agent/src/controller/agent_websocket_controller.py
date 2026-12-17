
from src.config.storage_config import StorageClass
from src.services.agent_service import AgentService
from src.services.conversation_service import ConversationService
from src.services.embedding_service import EmbeddingService
from src.utils.agent_utils import AiFactory

import asyncio
from datetime import datetime, timezone
from fastapi import WebSocket, WebSocketDisconnect
class AgentWebSocketController:
    def __init__(
        self,
        agent_service: AgentService,
        conversation_service: ConversationService,
        embedding_service: EmbeddingService,
        ai_factory: AiFactory,
        storage_config: StorageClass,
    ):
        self.agent_service = agent_service
        self.conversation_service = conversation_service
        self.embedding_service = embedding_service
        self.agent_utils = ai_factory
        self.storage_config = storage_config
    async def handleMessage(self, websocket: WebSocket, user_id: str):
        await websocket.accept()
        try:
            while True:
                payload = await websocket.receive_json()
                prompt = payload.get("prompt", "")
                thread_id = payload.get("thread_id")
                filename = payload.get("filename")
                approve = bool(payload.get("approve", False))

                resolved_thread_id = self.conversation_service.generate_thread_id(thread_id)
                conversation_id, conversation_name = (
                    await self.conversation_service.resolve_conversation(
                        resolved_thread_id, user_id
                    )
                )
                
                # picking which agent to use based on user type of query ------------/
                agent_name = await self.agent_utils.resolve_agent_name(
                    approve, prompt or "", self.embedding_service
                )

                if filename:
                    prompt = (
                        f"[User just uploaded file: {filename} (user_id={user_id})]\n"
                        f"{prompt or 'Summarize the uploaded file.'}"
                    )
                else:
                    prompt = f"[user_id={user_id}]\n{prompt}"

                user_timestamp = datetime.now(timezone.utc).isoformat()
                ai_success, final_content = await self.agent_service.stream_generate(
                    prompt=prompt or "",
                    user_id=int(user_id),
                    conversation_id=conversation_id,
                    conversation_name=conversation_name,
                    memories=[],
                    websocket=websocket,
                    agent_name=agent_name,
                    resume=approve,
                )

                if final_content.get("paused"):
                    print(f"Waiting for email approval on thread {resolved_thread_id}")
                    await websocket.send_json(
                        {
                            "type": "approval_required",
                            "tool_calls": final_content["tool_calls"],
                            "thread_id": resolved_thread_id,
                        }
                    )
                    continue

                final_title = (
                    conversation_name
                    or final_content.get("conversation_name")
                    or "New Chat"
                )
                
                # sending message over  queue for storing in cht-service -------------/
                ai_payload = await self.conversation_service.push_conversation_turn(
                    conversation_id=conversation_id,
                    user_id=user_id,
                    user_prompt=prompt or "",
                    ai_answer=final_content.get("answer", ""),
                    conversation_name=final_title,
                    user_timestamp=user_timestamp,
                    ai_data=final_content.get("data"),
                )

                # doing a background task for text storing in pg vector based on importance
                if final_content.get("importance", 0) >= 7:
                    asyncio.create_task(
                        self.embedding_service.store_text_in_pgvector(
                            prompt or "", str(user_id), resolved_thread_id
                        )
                    )

                await websocket.send_json(
                    {
                        "type": "done",
                        "success": ai_success,
                        "ai_content": ai_payload,
                        "thread_id": resolved_thread_id,
                        "importance": final_content.get("importance", 0),
                    }
                )
        except WebSocketDisconnect:
            print(f"WebSocket disconnected for user {user_id}")
        except Exception as e:
            await websocket.send_json({"success": False, "message": str(e)})