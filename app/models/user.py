from datetime import datetime

from pydantic import EmailStr
from sqlmodel import Field, Relationship

from .base import Model


class User(Model, table=True):
    __tablename__ = "user"

    username: str = Field(min_length=4, index=True, unique=True)
    phone: str = Field(min_length=10, max_length=20, unique=True, index=True)
    firstName: str = Field(min_length=2)
    lastName: str = Field(min_length=2)
    statusMessage: str
    lastSeen: datetime
    isVerified: bool = False

    sessions: list["Session"] = Relationship(back_populates="user")

    class Config:
        from_attributes = True
