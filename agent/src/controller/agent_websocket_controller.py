import asyncio
from datetime import datetime, timezone
from typing import Any
from fastapi import HTTPException, WebSocket, WebSocketDisconnect
from src.registry.user_package_registry import auth_middleware
from flexmantra_auth import StorageConfig as StorageClass
from src.services.conversation_service import ConversationService
from src.services.embedding_service import EmbeddingService
from src.utils.agent_utils import AiFactory


class AgentWebSocketController:
    def __init__(
        self,
        agent_service: Any,
        conversation_service: ConversationService,
        embedding_service: EmbeddingService,
        ai_factory: AiFactory,
        storage_config: StorageClass,
        agent_services: dict[str, Any] | None = None,
    ):
        self.agent_service = agent_service
        self.conversation_service = conversation_service
        self.embedding_service = embedding_service
        self.agent_utils = ai_factory
        self.storage_config = storage_config
        self.agent_services = agent_services or {}

    async def handleMessage(self, websocket: WebSocket, user_id: str):
        try:
            auth_ctx = await auth_middleware.is_user(websocket)  # type: ignore[arg-type]
            user_id = auth_ctx.user.id
        except HTTPException:
            await websocket.close(code=1008)
            return

        await websocket.accept()
        try:
            while True:
                payload = await websocket.receive_json()
                prompt = payload.get("prompt", "")
                thread_id = payload.get("thread_id")
                filename = payload.get("filename")
                approve = bool(payload.get("approve", False))

                # resolving thread & conversation ----------------/
                resolved_thread_id = self.conversation_service.generate_thread_id(thread_id)
                conversation_id, conversation_name = (
                    await self.conversation_service.resolve_conversation(
                        resolved_thread_id, user_id
                    )
                )

                # routing query to matching agent(s) -------------/
                agent_names = await self.agent_utils.resolve_agent_names(
                    approve, prompt or "", self.embedding_service
                )

                formatted_prompt = (
                    f"[User just uploaded file: {filename} (user_id={user_id})]\n{prompt or 'Summarize the uploaded file.'}"
                    if filename
                    else f"[user_id={user_id}]\n{prompt}"
                )

                # running matched agents concurrently ------------/
                user_timestamp = datetime.now(timezone.utc).isoformat()
                results = await asyncio.gather(
                    *(
                        self.agent_services.get(name, self.agent_service).stream_generate(
                            prompt=formatted_prompt,
                            user_id=user_id,
                            conversation_id=conversation_id,
                            conversation_name=conversation_name,
                            memories=[],
                            websocket=websocket,
                            agent_name=name,
                            resume=approve,
                        )
                        for name in agent_names
                    )
                )
                # merging the messages result ----------------/
                # merging results & checking HITL pause ----------/
                merged = self.agent_utils.merge_agent_results(results)
                agent_key_map = {
                    "meal_agent": "mealPlan",
                    "workout_agent": "workoutPlan",
                    "email_agent": "email",
                }
                merged["data"] = [
                    (
                        fc["data"]
                        if isinstance(fc.get("data"), dict) and agent_key_map.get(name, name) in fc["data"]
                        else {agent_key_map.get(name, name): fc["data"]}
                    )
                    for name, (_, fc) in zip(agent_names, results)
                    if fc.get("data") is not None
                ]
                if merged.get("paused"):
                    print(f"Waiting for email approval on thread {resolved_thread_id}")
                    await websocket.send_json(
                        {
                            "type": "approval_required",
                            "tool_calls": merged["tool_calls"],
                            "thread_id": resolved_thread_id,
                        }
                    )
                    continue

                # pushing conversation turn to SQS ---------------/
                final_title = (
                    conversation_name or merged.get("conversation_name") or "New Chat"
                )

                # saving payload inside sqs for storing messages
                ai_payload = await self.conversation_service.push_conversation_turn(
                    conversation_id=conversation_id,
                    user_id=user_id,
                    user_prompt=formatted_prompt,
                    ai_answer=merged["answer"],
                    conversation_name=final_title,
                    user_timestamp=user_timestamp,
                    ai_data=merged["data"],
                )
                # if importance greater than 7 then store in pg-vector for further reference
                # storing high-importance prompt in pgvector -----/
                if merged["importance"] >= 7:
                    asyncio.create_task(
                        self.embedding_service.store_text_in_pgvector(
                            formatted_prompt, str(user_id), resolved_thread_id
                        )
                    )
                
                # finally send the response 
                await websocket.send_json(
                    {
                        "type": "done",
                        "success": merged["ai_success"],
                        "ai_content": ai_payload,
                        "thread_id": resolved_thread_id,
                        "importance": merged["importance"],
                    }
                )
        except WebSocketDisconnect:
            print(f"WebSocket disconnected for user {user_id}")
        except Exception as e:
            await websocket.send_json({"success": False, "message": str(e)})
