import asyncio
from datetime import datetime, timezone
from fastapi import BackgroundTasks, File, Form, Request, UploadFile
from pydantic import BaseModel, Field
from src.config.storage_config import StorageClass
from src.services.agent_service import AgentService
from src.services.conversation_service import ConversationService
from src.services.embedding_service import EmbeddingService
from src.utils.agent_utils import AiFactory


class GenerateRequest(BaseModel):
    prompt: str = Field(..., description="the user query or instruction")
    user_id: int | None = None
    thread_id: str | None = Field(default=None, description="Unique conversation thread ID")


class AgentController:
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

    async def generate(
        self, body: GenerateRequest, request: Request, background_tasks: BackgroundTasks
    ):
        try:
            data = body.model_dump()
            prompt = data["prompt"]
            user_id = data["user_id"]
            thread_id = data["thread_id"]
            if prompt is None or user_id is None:
                raise Exception("Define the prompt")

            conv = await self.conversation_service.resolve_conversation(
                thread_id, user_id
            )
            conversation_id = conv["conversation_id"]
            conversation_name = conv["conversation_name"]

            memories = await self.embedding_service.search_memories(prompt, user_id)

            ai_success, final_content = await self.agent_service.generate(
                prompt=prompt,
                user_id=user_id,
                conversation_id=conversation_id,
                conversation_name=conversation_name,
                memories=memories,
                request=request,
            )

            final_title = (
                conversation_name
                or final_content.get("conversation_name")
                or "New Chat"
            )

            await self.conversation_service.save_conversation(
                conversation_id=conversation_id,
                user_id=user_id,
                conversation_name=conversation_name,
                final_title=final_title,
            )

            await self.conversation_service.push_to_queue(
                {
                    "conversationId": conversation_id,
                    "senderId": str(user_id),
                    "senderType": "ai" if ai_success else "user",
                    "content": final_content.get("answer", ""),
                    "conversationName": final_title,
                }
            )

            if ai_success:
                self.embedding_service.schedule_memory_storing(
                    background_tasks,
                    final_content,
                    user_id,
                    prompt,
                )

            return {
                "success": ai_success,
                "message": (
                    "Ai response has been generated"
                    if ai_success
                    else "Ai failed, error saved to conversation"
                ),
                "conversation_id": conversation_id,
                "conversation_name": final_title,
                "response": final_content,
            }
        except Exception as e:
            return {
                "message": f"Error has happened {str(e)}",
                "success": False,
            }

    async def upload_file(
        self,
        request:Request,
       
        file: UploadFile | None = File(None),
        user_id: str | None = Form(None),
        thread_id: str | None = Form(None),
        prompt: str | None = Form(None),
    ):
        try:
            self.agent_utils.validate_upload_request(file, user_id)
            resolved_thread_id = self.conversation_service.generate_thread_id(thread_id)

            pg_vector_data = []
            file_bytes: bytes | None = None
            if file and file.filename:
                file_bytes = await file.read()
                await file.seek(0)
                pg_vector_data = await self.embedding_service.file_to_embedding_handler(
                    file=file,
                    user_id=str(user_id),
                    thread_id=resolved_thread_id,
                )
                await self.embedding_service.store_embeddings(pg_vector_data)
            
            # getting the existing conversation details -----------/
            conv = await self.conversation_service.resolve_conversation(resolved_thread_id, user_id)
            conversation_id, conversation_name = conv["conversation_id"], conv["conversation_name"]

            if file and file.filename:
                prompt = f"[User just uploaded file: {file.filename} (user_id={user_id})]\n{prompt or 'Summarize the uploaded file.'}"

            # invoking the agent (and uploading to S3 in parallel) --/
            user_timestamp = datetime.now(timezone.utc).isoformat()
            file_url: str | None = None
            if file and file.filename and file_bytes is not None:
                (ai_success, final_content), file_url = await asyncio.gather(
                    self.agent_service.generate(
                        prompt=prompt or "",
                        user_id=int(user_id),
                        conversation_id=conversation_id,
                        conversation_name=conversation_name,
                        memories=[],
                        request=request,
                    ),
                    self.storage_config.upload_file(
                        file_bytes=file_bytes,
                        user_id=str(user_id),
                        filename=file.filename,
                        content_type=file.content_type,
                    ),
                )
            else:
                ai_success, final_content = await self.agent_service.generate(
                    prompt=prompt or "",
                    user_id=int(user_id),
                    conversation_id=conversation_id,
                    conversation_name=conversation_name,
                    memories=[],
                    request=request,
                )
            final_title = (
                conversation_name
                or final_content.get("conversation_name")
                or "New Chat"
            )

            # pushing the message into queue for chat service ----------------------/
            ai_payload = await self.conversation_service.push_conversation_turn(
                conversation_id=conversation_id,
                user_id=user_id,
                user_prompt=prompt or "",
                ai_answer=final_content.get("answer", ""),
                conversation_name=final_title,
                user_timestamp=user_timestamp,
                attachments=[file_url] if file_url else None,
                ai_data=final_content.get("data"),
            )
            return {
                "success": True,
                "message": "Response has been generated",
                "ai_content": ai_payload,
                "thread_id": resolved_thread_id,
                "file_url": file_url,
            }
        except Exception as e:
            return {
                "success": False,
                "message": f"Error uploading file: {str(e)}",
            }
