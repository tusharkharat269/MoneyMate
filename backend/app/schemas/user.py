from pydantic import BaseModel, EmailStr, Field
from typing import Optional
from datetime import datetime


# User schemas
class UserBase(BaseModel):
    email: EmailStr
    name: Optional[str] = None


class UserCreate(UserBase):
    provider: str = "google"
    provider_id: str
    picture: Optional[str] = None


# Email/password auth (no OAuth)
class RegisterRequest(BaseModel):
    email: EmailStr
    password: str = Field(..., min_length=8, max_length=128)
    name: Optional[str] = None


class LoginRequest(BaseModel):
    email: EmailStr
    password: str


class UserUpdate(BaseModel):
    name: Optional[str] = None
    picture: Optional[str] = None


class UserResponse(UserBase):
    id: str
    picture: Optional[str] = None
    provider: Optional[str] = None
    is_active: bool
    is_verified: bool
    created_at: datetime
    last_login: Optional[datetime] = None
    
    class Config:
        from_attributes = True


# Token schemas
class Token(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"


class TokenPayload(BaseModel):
    sub: Optional[str] = None
    exp: Optional[int] = None
    type: Optional[str] = None


class RefreshTokenRequest(BaseModel):
    refresh_token: str


# OAuth schemas
class GoogleAuthResponse(BaseModel):
    """Response from Google OAuth callback"""
    user: UserResponse
    access_token: str
    refresh_token: str
    token_type: str = "bearer"


class GoogleUserInfo(BaseModel):
    """Google user information from ID token"""
    email: EmailStr
    name: Optional[str] = None
    picture: Optional[str] = None
    sub: str  # Google's user ID
    email_verified: bool = False


# General response schemas
class MessageResponse(BaseModel):
    message: str
    detail: Optional[str] = None


class ErrorResponse(BaseModel):
    error: str
    detail: Optional[str] = None
