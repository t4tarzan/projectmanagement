from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field

from app.schemas.user import User


class CommentBase(BaseModel):
    """Base schema for comment data."""
    content: str = Field(..., min_length=1, max_length=2000)
    task_id: int


class CommentCreate(CommentBase):
    """Schema for creating a new comment."""
    pass


class CommentUpdate(BaseModel):
    """Schema for updating a comment."""
    content: str = Field(..., min_length=1, max_length=2000)


class CommentInDBBase(CommentBase):
    """Base schema for comment data stored in DB."""
    id: int
    author_id: int
    is_edited: bool = False
    created_at: datetime
    updated_at: datetime

    class Config:
        orm_mode = True


class Comment(CommentInDBBase):
    """Schema for comment response."""
    pass


class CommentInResponse(Comment):
    """Extended comment schema with related data."""
    author: User
    task: "TaskInResponse"


# Import TaskInResponse here to avoid circular imports
from app.schemas.task import TaskInResponse

# Update forward references
CommentInResponse.update_forward_refs()
