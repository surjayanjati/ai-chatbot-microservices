from datetime import datetime, timezone
from enum import Enum
from typing import Optional
from beanie import Document, Indexed
from pydantic import Field


class HeightUnit(str, Enum):
    CM = "cm"
    FT = "ft"
    IN = "in"


class WeightUnit(str, Enum):
    KG = "kg"
    LBS = "lbs"


class SexEnum(str, Enum):
    MALE = "male"
    FEMALE = "female"
    OTHER = "other"


class UserDetailsModel(Document):
    userId: Indexed(str, unique=True)
    height: float = Field(..., gt=0)
    heightUnit: HeightUnit = Field(default=HeightUnit.CM)
    weight: float = Field(..., gt=0)
    weightUnit: WeightUnit = Field(default=WeightUnit.KG)
    birthDate: Optional[datetime] = None
    age: int = Field(..., ge=0)
    sex: SexEnum
    activityLevel: Optional[float] = Field(default=None, ge=0)
    gymAccess: Optional[bool] = None
    injuries: list[str] = Field(default_factory=list)
    createdAt: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    updatedAt: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

    class Settings:
        name = "userdetails"
