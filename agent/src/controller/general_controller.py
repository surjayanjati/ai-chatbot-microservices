import asyncio
from fastapi import File, Form, UploadFile
from pydantic import BaseModel, Field
from flexmantra_auth import StorageConfig as StorageClass
from src.services.conversation_service import ConversationService
from src.services.embedding_service import EmbeddingService
from src.utils.agent_utils import AiFactory


class AgentRouterRequest(BaseModel):
    keyword: str | list[str] = Field(..., description="Sample query/keyword or list of keywords")
    agent_name: str = Field(..., min_length=1, description="Target agent name")


class GeneralController:
    def __init__(
        self,
        conversation_service: ConversationService,
        embedding_service: EmbeddingService,
        ai_factory: AiFactory,
        storage_config: StorageClass,
    ):
        self.conversation_service = conversation_service
        self.embedding_service = embedding_service
        self.agent_utils = ai_factory
        self.storage_config = storage_config

    async def _embed_and_store(
        self, file: UploadFile, user_id: str, thread_id: str
    ) -> list:
        pg_vector_data = await self.embedding_service.file_to_embedding_handler(
            file=file,
            user_id=user_id,
            thread_id=thread_id,
        )
        await self.embedding_service.store_embeddings(pg_vector_data)
        return pg_vector_data

    async def upload_file(
        self,
        file: UploadFile = File(...),
        user_id: str | None = Form(None),
        thread_id: str | None = Form(None),
    ):
        try:
            self.agent_utils.validate_upload_request(file, user_id)
            if not file or not file.filename:
                raise ValueError("file is required")

            resolved_thread_id = self.conversation_service.generate_thread_id(thread_id)
            file_bytes = await file.read()
            await file.seek(0)

            pg_vector_data, file_url = await asyncio.gather(
                self._embed_and_store(file, str(user_id), resolved_thread_id),
                self.storage_config.upload_file(
                    file_bytes=file_bytes,
                    user_id=str(user_id),
                    filename=file.filename,
                    content_type=file.content_type,
                ),
            )

            return {
                "success": True,
                "thread_id": resolved_thread_id,
                "filename": file.filename,
                "file_url": file_url,
                "embeddings_count": len(pg_vector_data),
            }
        except Exception as e:
            return {
                "success": False,
                "message": f"Error uploading file: {str(e)}",
            }

    async def add_route(self, body: AgentRouterRequest | list[AgentRouterRequest]):
        try:
            items = body if isinstance(body, list) else [body]
            results = []
            for item in items:
                keywords = item.keyword if isinstance(item.keyword, list) else [item.keyword]
                for kw in keywords:
                    kw_clean = kw.strip()
                    if not kw_clean:
                        continue
                    res = await self.embedding_service.add_agent_route(
                        keyword=kw_clean,
                        agent_name=item.agent_name.strip(),
                    )
                    results.append(res)
            return {"success": True, "count": len(results), "results": results}
        except Exception as e:
            return {"success": False, "message": f"Error adding route: {str(e)}"}

    async def get_routes(self):
        try:
            routes = await self.embedding_service.list_agent_routes()
            return {"success": True, "count": len(routes), "routes": routes}
        except Exception as e:
            return {"success": False, "message": f"Error fetching routes: {str(e)}"}
