from src.helper.db_helper import DbHelper
from src.models.user_conversation_model import Conversations, UserConversationModel


class UserConversationDbHelper:
    """Outer helper for UserConversationModel using DbHelper."""

    def __init__(self, model: type[UserConversationModel], db_helper: DbHelper):
        self.model = model
        self.db_helper = db_helper

    async def create_or_add_conversation(
        self, user_id: str, conversation_id: str, conversation_name: str
    ) -> UserConversationModel:
        """Create user conversation doc if missing, or push conversation if user exists."""
        existing = await self.db_helper.find_one(self.model, {"userId": user_id})
        new_conversation = Conversations(
            conversationId=conversation_id,
            conversationName=conversation_name,
        )

        if existing is None:
            doc = self.model(userId=user_id, conversations=[new_conversation])
            return await self.db_helper.create(doc)

        already_exists = any(
            c.conversationId == conversation_id for c in existing.conversations
        )
        if already_exists:
            return existing

        updated = await self.db_helper.push_to_array(
            self.model,
            {"userId": user_id},
            "conversations",
            new_conversation,
        )
        return updated or existing

    async def get_by_conversation_id(
        self, conversation_id: str, user_id: str | None = None
    ) -> Conversations | None:
        """Fetch a single conversation entry by conversationId (and optional userId)."""
        query: dict = {"conversations.conversationId": conversation_id}
        if user_id is not None:
            query["userId"] = user_id

        doc = await self.db_helper.find_one(self.model, query)
        if doc is None:
            return None

        for conv in doc.conversations:
            if conv.conversationId == conversation_id:
                return conv
        return None

    async def get_user_conversations(self, user_id: str) -> UserConversationModel | None:
        """Fetch the full UserConversationModel document for a userId."""
        return await self.db_helper.find_one(self.model, {"userId": user_id})
