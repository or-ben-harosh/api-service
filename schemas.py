"""Pydantic schemas for API request/response validation."""

from pydantic import BaseModel, EmailStr, Field
from typing import Optional, List


class RegisterRequest(BaseModel):
    """Request schema for user registration."""
    email: EmailStr
    password: str = Field(..., min_length=8)
    name: Optional[str] = None

    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "email": "user@example.com",
                    "password": "securePassword123",
                    "name": "John Doe"
                }
            ]
        }
    }


class RegisterResponse(BaseModel):
    """Response schema for user registration."""
    message: str
    user_id: int

    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "message": "User registered successfully",
                    "user_id": 1
                }
            ]
        }
    }


class LoginRequest(BaseModel):
    """Request schema for user login."""
    email: EmailStr
    password: str

    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "email": "user@example.com",
                    "password": "securePassword123"
                }
            ]
        }
    }


class UserResponse(BaseModel):
    """User information in responses."""
    id: int
    email: str
    name: Optional[str] = None


class LoginResponse(BaseModel):
    """Response schema for user login."""
    message: str
    token: str
    user: UserResponse

    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "message": "Login successful",
                    "token": "a1b2c3d4e5f6...",
                    "user": {
                        "id": 1,
                        "email": "user@example.com",
                        "name": "John Doe"
                    }
                }
            ]
        }
    }


class ProfileResponse(BaseModel):
    """Response schema for user profile."""
    id: int
    email: str
    name: Optional[str] = None
    created_at: Optional[str] = None

    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "id": 1,
                    "email": "user@example.com",
                    "name": "John Doe",
                    "created_at": "2025-12-09T10:30:00"
                }
            ]
        }
    }


class UpdateProfileRequest(BaseModel):
    """Request schema for profile update."""
    name: Optional[str] = None

    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "name": "Jane Doe"
                }
            ]
        }
    }


class UserListItem(BaseModel):
    """User item in list response."""
    id: int
    email: str
    name: Optional[str] = None
    created_at: Optional[str] = None


class UsersListResponse(BaseModel):
    """Response schema for users list."""
    users: List[UserListItem]
    count: int

    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "users": [
                        {
                            "id": 1,
                            "email": "user@example.com",
                            "name": "John Doe",
                            "created_at": "2025-12-09T10:30:00"
                        }
                    ],
                    "count": 1
                }
            ]
        }
    }


class MessageResponse(BaseModel):
    """Generic message response."""
    message: str

    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "message": "Operation successful"
                }
            ]
        }
    }


class HealthResponse(BaseModel):
    """Health check response."""
    status: str
    service: str
    version: str

    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "status": "healthy",
                    "service": "api-service",
                    "version": "1.0.0"
                }
            ]
        }
    }

