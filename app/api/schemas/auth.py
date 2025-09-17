from sqlmodel import Field, SQLModel


class LoginSchema(SQLModel):
    phone: str = Field(min_length=10, max_length=20)
    deviceId: str = Field(max_length=255)
