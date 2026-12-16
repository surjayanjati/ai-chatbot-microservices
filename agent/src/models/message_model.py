from datetime import datetime, timezone
from enum import Enum
from beanie import Document
from pydantic import Field
from pymongo import ASCENDING, IndexModel

# user role enum ---------------------------------/

class MessageRole(str, Enum):
    USER = "user"
    ASSISTANT = "assistant"
    SYSTEM = "system"

# main class -------------------------------------/


class Message(Document):
    conversation_id: str
    user_id: str
    role: MessageRole
    content: str
    createdAt: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

    class Settings:
        name = "messages"
        indexes = [
            IndexModel([("conversation_id", ASCENDING)]),
        ]