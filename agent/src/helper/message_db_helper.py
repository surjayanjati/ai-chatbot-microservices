from typing import Any
from beanie import PydanticObjectId
from src.helper.db_helper import DbHelper
from src.models.message_model import Message


class MessageDbHelper:
    """Helper for Message CRUD operations using DbHelper."""

    def __init__(self, model: type[Message], db_helper: DbHelper):
        self.model = model
        self.db_helper = db_helper

    async def create_messages(self, messages: list[Message | dict[str, Any]]):
        """Store multiple Message documents in MongoDB."""
        docs = [
            msg if isinstance(msg, self.model) else self.model(**msg)
            for msg in messages
        ]
        if not docs:
            return []
        return await self.db_helper.insert_many(self.model, docs)

    async def get_messages_by_conversation_id(self, conversation_id: str) -> list[Message]:
        """Fetch all messages for a conversation ordered by createdAt."""
        if PydanticObjectId.is_valid(conversation_id):
            query: dict[str, Any] = {"conversation_id.$id": PydanticObjectId(conversation_id)}
        else:
            query = {"conversation_id": conversation_id}

        return await self.db_helper.find_many(
            self.model,
            query=query,
            sort="+createdAt",
        )
