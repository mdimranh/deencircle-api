from datetime import datetime

from sqlmodel import Field, SQLModel


class LoginSchema(SQLModel):
    phone: str = Field(min_length=10, max_length=20)
    deviceId: str = Field(max_length=255)


class PhoneVerificationSchema(SQLModel):
    phone: str = Field(min_length=10, max_length=20)
    deviceId: str = Field(max_length=255)
    code: str = Field(min_length=6, max_length=6)


class DeviceSchema(SQLModel):
    firebaseToken: str
    deviceId: str


class SessionSchema(SQLModel):
    id: int
    deviceId: str
    token: str
    userId: int

    class Config:
        orm_mode = True


class UserSchema(SQLModel):
    id: int
    phone: str
    username: str
    firstName: str | None
    lastName: str | None
    statusMessage: str

    class Config:
        orm_mode = True


class AuthResponseSchema(SQLModel):
    user: UserSchema
    session: SessionSchema
