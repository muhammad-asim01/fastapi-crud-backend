from datetime import datetime

from pydantic import BaseModel, Field


class UserCreate(BaseModel):
    username: str = Field(min_length=3, max_length=100)
    email: str = Field(min_length=3, max_length=100)
    password: str = Field(min_length=8, max_length=100)


class UserLogin(BaseModel):
    email: str = Field(min_length=3, max_length=100)
    password: str = Field(min_length=8, max_length=100)


class UserLoginResponse(BaseModel):
    id: int
    username: str
    email: str
    created_at: datetime
    updated_at: datetime
    access_token: str
    refresh_token: str


class UserRefreshTokenResponse(BaseModel):
    access_token: str
    refresh_token: str


class UserRegisterResponse(BaseModel):
    pass
