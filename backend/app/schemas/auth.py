import uuid

from datetime import datetime

from pydantic import (
    BaseModel,
    EmailStr,
    Field,
    ConfigDict
)


class RegisterRequest(BaseModel):

    name: str = Field(
        min_length=2,
        max_length=100
    )

    email: EmailStr = Field(max_length=255)

    password: str = Field(
        min_length=8,
        max_length=128
    )


class LoginRequest(BaseModel):

    email: EmailStr = Field(max_length=255)

    password: str = Field(
        min_length=1,
        max_length=128
    )


class UserResponse(BaseModel):

    id: uuid.UUID

    name: str

    email: EmailStr

    created_at: datetime

    model_config = ConfigDict(
        from_attributes=True
    )


class TokenResponse(BaseModel):

    access_token: str

    refresh_token: str

    token_type: str = "bearer"


class LoginResponse(TokenResponse):

    user: UserResponse


class RefreshRequest(BaseModel):

    refresh_token: str = Field(
        min_length=1,
        max_length=4096
    )


class AccessTokenResponse(BaseModel):

    access_token: str

    token_type: str = "bearer"