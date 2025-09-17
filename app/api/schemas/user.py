from pydantic import EmailStr
from sqlmodel import Field, SQLModel


class UserSchema(SQLModel):
    email: EmailStr
    password: str
