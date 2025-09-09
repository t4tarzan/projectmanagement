# Import all schemas to make them available when importing from app.schemas
from .token import Token, TokenPayload
from .user import User, UserCreate, UserInDB, UserUpdate, UserInResponse
from .project import (
    Project, 
    ProjectCreate, 
    ProjectInDBBase as ProjectInDB,  # Alias ProjectInDBBase as ProjectInDB for backward compatibility
    ProjectUpdate,
    ProjectInResponse,
    ProjectDetail,
    ProjectMember,
    ProjectMemberCreate,
    ProjectMemberUpdate
)
from .task import (
    Task, 
    TaskCreate, 
    TaskInDBBase as TaskInDB,  # Alias TaskInDBBase as TaskInDB for backward compatibility
    TaskUpdate,
    TaskInResponse,
    TaskDetail,
    TaskStatus,
    TaskPriority
)
from .label import Label, LabelCreate, LabelInDBBase as LabelInDB, LabelUpdate, LabelInResponse
from .comment import Comment, CommentCreate, CommentInDBBase as CommentInDB, CommentUpdate, CommentInResponse

# Re-export all schemas for easier imports
__all__ = [
    'Token',
    'TokenPayload',
    'User', 
    'UserCreate', 
    'UserInDB', 
    'UserUpdate',
    'UserInResponse',
    'Project',
    'ProjectCreate',
    'ProjectInDB',
    'ProjectUpdate',
    'ProjectInResponse',
    'ProjectDetail',
    'ProjectMember',
    'ProjectMemberCreate',
    'ProjectMemberUpdate',
    'Task',
    'TaskCreate',
    'TaskInDB',
    'TaskUpdate',
    'TaskInResponse',
    'TaskDetail',
    'TaskStatus',
    'TaskPriority',
    'Label',
    'LabelCreate',
    'LabelInDB',
    'LabelUpdate',
    'LabelInResponse',
    'Comment',
    'CommentCreate',
    'CommentInDB',
    'CommentUpdate',
    'CommentInResponse'
]
