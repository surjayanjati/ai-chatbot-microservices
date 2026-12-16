from datetime import datetime, timezone
from beanie import Document
from pydantic import BaseModel, Field
from pymongo import ASCENDING, IndexModel


# main class for the user_conversation ---------------------------/

class Conversations(BaseModel):
    conversationId: str
    conversationName: str
    createdAt: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))


class UserConversationModel(Document):
    userId: str
    conversations: list[Conversations] = Field(default_factory=list)
    createdAt: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

    class Settings:
        name = "user_conversations"
        indexes = [
            IndexModel([("userId", ASCENDING)], unique=True),
        ]
