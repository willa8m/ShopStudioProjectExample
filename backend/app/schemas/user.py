from datetime import datetime

from pydantic import EmailStr, Field

from app.models.enums import UserRole, UserStatus
from app.schemas.common import ApiModel


class UserRead(ApiModel):
    id: str
    name: str
    email: EmailStr
    role: UserRole
    status: UserStatus
    created_at: datetime
    updated_at: datetime


class RegisterRequest(ApiModel):
    name: str = Field(min_length=2, max_length=80)
    email: EmailStr
    password: str = Field(min_length=8, max_length=256)


class LoginRequest(ApiModel):
    email: EmailStr
    password: str = Field(min_length=1, max_length=256)


class AuthResponse(ApiModel):
    user: UserRead
    access_token: str
