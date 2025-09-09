from datetime import datetime, date
from enum import Enum
from typing import List, Optional, TYPE_CHECKING

from pydantic import BaseModel, Field, validator

# Use string literals for type hints to avoid circular imports
if TYPE_CHECKING:
    from app.schemas.user import User
    from app.schemas.label import LabelInResponse
    from app.schemas.project import ProjectInResponse
    from app.schemas.comment import CommentInResponse


class TaskStatus(str, Enum):
    """Task status options."""
    TODO = "todo"
    IN_PROGRESS = "in_progress"
    IN_REVIEW = "in_review"
    DONE = "done"


class TaskPriority(str, Enum):
    """Task priority levels."""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"


class TaskBase(BaseModel):
    """Base schema for task data."""
    title: str = Field(..., min_length=3, max_length=200)
    description: Optional[str] = Field(None, max_length=2000)
    status: TaskStatus = TaskStatus.TODO
    priority: TaskPriority = TaskPriority.MEDIUM
    due_date: Optional[date] = None
    project_id: int
    assignee_id: Optional[int] = None


class TaskCreate(TaskBase):
    """Schema for creating a new task."""
    label_ids: List[int] = Field(default_factory=list)


class TaskUpdate(BaseModel):
    """Schema for updating a task."""
    title: Optional[str] = Field(None, min_length=3, max_length=200)
    description: Optional[str] = Field(None, max_length=2000)
    status: Optional[TaskStatus] = None
    priority: Optional[TaskPriority] = None
    due_date: Optional[date] = None
    assignee_id: Optional[int] = None
    label_ids: Optional[List[int]] = None


class TaskInDBBase(TaskBase):
    """Base schema for task data stored in DB."""
    id: int
    reporter_id: int
    is_active: bool = True
    created_at: datetime
    updated_at: datetime

    class Config:
        orm_mode = True


class Task(TaskInDBBase):
    """Schema for task response."""
    pass


class TaskInResponse(Task):
    """Extended task schema with related data."""
    reporter: 'User'
    assignee: Optional['User'] = None
    labels: List['LabelInResponse'] = []
    comment_count: int = 0


class TaskDetail(TaskInResponse):
    """Detailed task schema with all related data."""
    project: 'ProjectInResponse'
    comments: List['CommentInResponse'] = []


# Import required models for forward references
from app.schemas.user import User
from app.schemas.label import LabelInResponse
from app.schemas.project import ProjectInResponse
from app.schemas.comment import CommentInResponse

# Update forward references with all required types
TaskDetail.update_forward_refs(
    ProjectInResponse=ProjectInResponse,
    CommentInResponse=CommentInResponse
)
TaskInResponse.update_forward_refs(
    User=User,
    LabelInResponse=LabelInResponse
)
