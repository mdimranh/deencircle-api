from datetime import datetime

from pydantic import EmailStr
from sqlmodel import Field, Relationship

from .base import Model
from .user import User


class Session(Model, table=True):
    __tablename__ = "session"

    deviceId: str = Field(max_length=255)
    token: str = Field(max_length=255)
    expiresAt: datetime

    userId: int = Field(foreign_key="user.id")
    user: User = Relationship(back_populates="sessions")

    class Config:
        from_attributes = True


class PhoneVerification(Model, table=True):
    __tablename__ = "phone_verification"

    phone: str = Field(min_length=10, max_length=20)
    deviceId: str = Field(max_length=255)
    code: str = Field(min_length=6, max_length=6)
    tryCount: int = 0
    expiresAt: datetime
