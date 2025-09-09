from datetime import datetime
from typing import Optional, List, TYPE_CHECKING

from pydantic import BaseModel, EmailStr, Field, validator

# Use string literals for type hints to avoid circular imports
if TYPE_CHECKING:
    from app.schemas.project import ProjectInResponse


class UserBase(BaseModel):
    """Base schema for user data."""
    email: Optional[EmailStr] = None
    full_name: Optional[str] = None
    is_active: Optional[bool] = True
    is_superuser: bool = False

    class Config:
        orm_mode = True
        arbitrary_types_allowed = True


class UserCreate(UserBase):
    """Schema for user creation."""
    email: EmailStr
    password: str = Field(..., min_length=6, max_length=100)
    full_name: str = Field(..., min_length=2, max_length=100)

    @validator('password')
    def validate_password_strength(cls, v):
        if len(v) < 6:
            raise ValueError('Password must be at least 6 characters long')
        return v


class UserUpdate(UserBase):
    """Schema for updating user data."""
    password: Optional[str] = Field(None, min_length=6, max_length=100)
    current_password: Optional[str] = Field(None, min_length=6, max_length=100)

    @validator('password')
    def password_required_with_current_password(cls, v, values):
        if v is not None and 'current_password' not in values:
            raise ValueError('Current password is required to set a new password')
        return v


class UserInDBBase(UserBase):
    """Base schema for user data stored in DB."""
    id: Optional[int] = None
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None

    class Config:
        orm_mode = True


class UserInDB(UserInDBBase):
    """Schema for user data stored in DB (includes hashed password)."""
    hashed_password: str


class User(UserInDBBase):
    """Schema for user response (excludes sensitive data)."""
    pass


class UserInResponse(BaseModel):
    """Schema for user response with additional data."""
    user: User


class UserProfile(BaseModel):
    """Extended user schema with related data."""
    projects: List['ProjectInResponse'] = []
    task_count: int = 0
    completed_task_count: int = 0

    class Config:
        orm_mode = True


class UserProfileResponse(BaseModel):
    """Response schema for user profile."""
    profile: UserProfile


# Update forward references
from app.schemas.project import ProjectInResponse
UserProfile.update_forward_refs(ProjectInResponse=ProjectInResponse)
