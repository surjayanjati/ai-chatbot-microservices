from datetime import datetime, timezone
from typing import Optional
from beanie import Document
from pydantic import BaseModel, Field
from pymongo import ASCENDING, IndexModel


class UserTargetElem(BaseModel):
    protein: float = Field(default=0, ge=0)
    calorie: float = Field(default=0, ge=0)
    weight: float = Field(default=0, ge=0)
    carbs: float = Field(default=0, ge=0)
    fat: float = Field(default=0, ge=0)
    fiber: float = Field(default=0, ge=0)
    water: float = Field(default=0, ge=0)
    steps: float = Field(default=0, ge=0)
    goal: Optional[str] = None
    targetWeight: Optional[float] = Field(default=None, ge=0)
    assignedBy: str = Field(default="user")
    createdAt: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))


class UserTargetsModel(Document):
    userId: str
    targets: list[UserTargetElem] = Field(default_factory=list)
    createdAt: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    updatedAt: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

    class Settings:
        name = "usertargets"
        indexes = [
            IndexModel([("userId", ASCENDING)], unique=True),
        ]


UserTargetModel = UserTargetsModel
