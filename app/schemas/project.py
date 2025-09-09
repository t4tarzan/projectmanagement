from datetime import datetime
from typing import List, Optional, TYPE_CHECKING
from pydantic import BaseModel, Field

# Use string literals for type hints to avoid circular imports
if TYPE_CHECKING:
    from app.schemas.user import User
    from app.schemas.task import TaskInResponse


class ProjectBase(BaseModel):
    """Base schema for project data."""
    name: str = Field(..., min_length=3, max_length=100)
    description: Optional[str] = Field(None, max_length=500)
    is_active: Optional[bool] = True


class ProjectCreate(ProjectBase):
    """Schema for creating a new project."""
    pass


class ProjectUpdate(BaseModel):
    """Schema for updating a project."""
    name: Optional[str] = Field(None, min_length=3, max_length=100)
    description: Optional[str] = Field(None, max_length=500)
    is_active: Optional[bool] = None


class ProjectInDBBase(ProjectBase):
    """Base schema for project data stored in DB."""
    id: int
    owner_id: int
    created_at: datetime
    updated_at: datetime

    class Config:
        orm_mode = True


class Project(ProjectInDBBase):
    """Schema for project response."""
    pass


class ProjectInResponse(Project):
    """Extended project schema with related data."""
    task_count: int = 0
    completed_task_count: int = 0
    member_count: int = 0


class ProjectDetail(BaseModel):
    """Detailed project schema with related data."""
    owner: 'User'
    members: List['ProjectMember'] = []
    recent_tasks: List['TaskInResponse'] = []


class ProjectMemberBase(BaseModel):
    """Base schema for project member data."""
    role: str = "member"  # 'admin', 'member', 'viewer'


class ProjectMemberCreate(ProjectMemberBase):
    """Schema for adding a member to a project."""
    user_id: int
    role: str = "member"


class ProjectMemberUpdate(ProjectMemberBase):
    """Schema for updating a project member's role."""
    role: str


class ProjectMember(BaseModel):
    """Schema for project member response."""
    user: 'User'
    joined_at: datetime

    class Config:
        orm_mode = True


# Update forward references
from app.schemas.user import User
from app.schemas.task import TaskInResponse

# Update forward references with all required types
ProjectDetail.update_forward_refs(
    User=User,
    TaskInResponse=TaskInResponse
)
ProjectMember.update_forward_refs(User=User)
