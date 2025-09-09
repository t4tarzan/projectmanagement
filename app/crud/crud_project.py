from typing import List, Optional, Type, TypeVar

from sqlalchemy.orm import Session

from app.crud.base import CRUDBase
from app.models import Project, ProjectMember, User
from app.schemas.project import ProjectCreate, ProjectUpdate, ProjectMemberCreate, ProjectMemberUpdate

ModelType = TypeVar("ModelType", bound=Project)

class CRUDProject(CRUDBase[Project, ProjectCreate, ProjectUpdate]):
    """CRUD operations for Project model."""

    def get_multi_by_owner(
        self, db: Session, *, owner_id: int, skip: int = 0, limit: int = 100
    ) -> List[Project]:
        """Get projects owned by a specific user."""
        return (
            db.query(self.model)
            .filter(Project.owner_id == owner_id)
            .offset(skip)
            .limit(limit)
            .all()
        )

    def get_multi_by_member(
        self, db: Session, *, user_id: int, skip: int = 0, limit: int = 100
    ) -> List[Project]:
        """Get projects where the user is a member."""
        return (
            db.query(Project)
            .join(Project.members)
            .filter(ProjectMember.user_id == user_id)
            .offset(skip)
            .limit(limit)
            .all()
        )

    def create_with_owner(
        self, db: Session, *, obj_in: ProjectCreate, owner_id: int
    ) -> Project:
        """Create a new project with the specified owner."""
        db_obj = Project(
            **obj_in.dict(exclude={"members"}),
            owner_id=owner_id,
        )
        db.add(db_obj)
        db.flush()  # Flush to get the project ID
        
        # Add the owner as an admin member
        self.add_member(
            db,
            project_id=db_obj.id,
            member_in={"user_id": owner_id, "role": "admin"},
            commit=False
        )
        
        db.commit()
        db.refresh(db_obj)
        return db_obj

    def add_member(
        self,
        db: Session,
        *,
        project_id: int,
        member_in: ProjectMemberCreate,
        commit: bool = True
    ) -> ProjectMember:
        """Add a member to a project."""
        # Check if user is already a member
        existing = (
            db.query(ProjectMember)
            .filter(
                ProjectMember.project_id == project_id,
                ProjectMember.user_id == member_in.user_id
            )
            .first()
        )
        
        if existing:
            # Update role if already a member
            existing.role = member_in.role
            db.add(existing)
        else:
            # Add new member
            member = ProjectMember(
                project_id=project_id,
                **member_in.dict()
            )
            db.add(member)
        
        if commit:
            db.commit()
        
        return member

    def remove_member(
        self, db: Session, *, project_id: int, user_id: int
    ) -> Optional[ProjectMember]:
        """Remove a member from a project."""
        member = (
            db.query(ProjectMember)
            .filter(
                ProjectMember.project_id == project_id,
                ProjectMember.user_id == user_id
            )
            .first()
        )
        
        if member:
            db.delete(member)
            db.commit()
        
        return member

    def update_member(
        self,
        db: Session,
        *,
        project_id: int,
        user_id: int,
        member_in: ProjectMemberUpdate
    ) -> Optional[ProjectMember]:
        """Update a member's role in a project."""
        member = (
            db.query(ProjectMember)
            .filter(
                ProjectMember.project_id == project_id,
                ProjectMember.user_id == user_id
            )
            .first()
        )
        
        if member:
            member.role = member_in.role
            db.add(member)
            db.commit()
            db.refresh(member)
        
        return member

    def get_members(
        self, db: Session, *, project_id: int, skip: int = 0, limit: int = 100
    ) -> List[User]:
        """Get all members of a project."""
        return (
            db.query(User)
            .join(ProjectMember, User.id == ProjectMember.user_id)
            .filter(ProjectMember.project_id == project_id)
            .offset(skip)
            .limit(limit)
            .all()
        )

    def is_member(
        self, db: Session, *, project_id: int, user_id: int
    ) -> bool:
        """Check if a user is a member of a project."""
        return (
            db.query(ProjectMember)
            .filter(
                ProjectMember.project_id == project_id,
                ProjectMember.user_id == user_id
            )
            .first()
            is not None
        )

    def is_admin(
        self, db: Session, *, project_id: int, user_id: int
    ) -> bool:
        """Check if a user is an admin of a project."""
        member = (
            db.query(ProjectMember)
            .filter(
                ProjectMember.project_id == project_id,
                ProjectMember.user_id == user_id
            )
            .first()
        )
        return member is not None and member.role == "admin"


# Create a singleton instance
project = CRUDProject(Project)
