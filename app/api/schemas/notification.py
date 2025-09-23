from datetime import datetime

from sqlmodel import Field, SQLModel


class NotificationSchema(SQLModel):
    title: str
    message: str
    userId: int
