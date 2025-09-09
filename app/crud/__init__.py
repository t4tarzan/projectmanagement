from .base import CRUDBase
from .crud_user import user
from .crud_project import project
from .crud_task import task
from .crud_comment import comment
from .crud_label import label

# Make the CRUD modules available at the package level
__all__ = [
    "CRUDBase",
    "user",
    "project",
    "task",
    "comment",
    "label",
]
