"""
Pydantic schemas for user-related requests and responses.
"""
from pydantic import BaseModel, EmailStr, Field, ConfigDict
from typing import Optional
from datetime import datetime, date
from enum import Enum


class UserRole(str, Enum):
    """User role enumeration."""
    ADMIN = "admin"
    LIBRARIAN = "librarian"
    MEMBER = "member"


class UserStatus(str, Enum):
    """User status enumeration."""
    ACTIVE = "active"
    INACTIVE = "inactive"


# ==================== REQUEST SCHEMAS ====================

class UserRegisterRequest(BaseModel):
    """Schema for user registration."""
    email: EmailStr
    password: str = Field(..., min_length=8, description="Password must be at least 8 characters")
    full_name: str = Field(..., min_length=2, max_length=255)


class UserLoginRequest(BaseModel):
    """Schema for user login."""
    email: EmailStr
    password: str


class UserCreateRequest(BaseModel):
    """Schema for admin creating a new user."""
    email: EmailStr
    password: str = Field(..., min_length=8)
    full_name: str = Field(..., min_length=2, max_length=255)
    role: UserRole = UserRole.MEMBER


class UserUpdateRoleRequest(BaseModel):
    """Schema for updating user role."""
    role: UserRole


class UserUpdateStatusRequest(BaseModel):
    """Schema for updating user status."""
    status: UserStatus


class UserProfileUpdateRequest(BaseModel):
    """Schema for updating user profile."""
    full_name: Optional[str] = Field(None, min_length=2, max_length=255)
    phone: Optional[str] = Field(None, max_length=20)
    address: Optional[str] = None
    date_of_birth: Optional[date] = None
    profile_picture_url: Optional[str] = None


class MemberProfileCreate(BaseModel):
    """Schema for creating member profile."""
    phone: Optional[str] = None
    address: Optional[str] = None
    date_of_birth: Optional[date] = None
    profile_picture_url: Optional[str] = None


# ==================== RESPONSE SCHEMAS ====================

class MemberProfileResponse(BaseModel):
    """Schema for member profile response."""
    id: int
    user_id: int
    phone: Optional[str] = None
    address: Optional[str] = None
    date_of_birth: Optional[date] = None
    membership_date: date
    profile_picture_url: Optional[str] = None
    created_at: datetime
    updated_at: datetime
    
    model_config = ConfigDict(from_attributes=True)


class UserResponse(BaseModel):
    """Schema for user response (basic info)."""
    id: int
    email: str
    full_name: str
    role: str
    status: str
    created_at: datetime
    
    model_config = ConfigDict(from_attributes=True)


class UserDetailResponse(BaseModel):
    """Schema for detailed user response with profile."""
    id: int
    email: str
    full_name: str
    role: str
    status: str
    created_at: datetime
    updated_at: datetime
    profile: Optional[MemberProfileResponse] = None
    
    model_config = ConfigDict(from_attributes=True)


class AuthTokenResponse(BaseModel):
    """Schema for authentication token response."""
    access_token: str
    refresh_token: Optional[str] = None
    token_type: str = "bearer"
    user: UserResponse


class UserListResponse(BaseModel):
    """Schema for paginated user list."""
    users: list[UserResponse]
    total: int
    page: int
    page_size: int


class GenrePreferenceResponse(BaseModel):
    """Schema for genre preference response."""
    genre_id: int
    genre_name: str
    preference_score: int
    
    model_config = ConfigDict(from_attributes=True)


class GenrePreferenceUpdateRequest(BaseModel):
    """Schema for updating genre preferences."""
    genre_id: int
    preference_score: int = Field(..., ge=1, le=10, description="Preference score between 1-10")
