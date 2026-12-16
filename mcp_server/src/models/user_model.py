from datetime import datetime, timezone
from beanie import Document
from pydantic import Field
from pymongo import ASCENDING, IndexModel


class UserModel(Document):
    user_id: str
    name: str | None = None
    email: str | None = None
    userDescription: str = ""
    createdAt: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    updatedAt: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

    class Settings:
        name = "users"
        indexes = [
            IndexModel([("user_id", ASCENDING)], unique=True),
            IndexModel([("email", ASCENDING)], unique=True, sparse=True),
        ]
