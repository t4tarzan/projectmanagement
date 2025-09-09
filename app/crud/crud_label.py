from typing import List, Optional

from sqlalchemy.orm import Session

from app.crud.base import CRUDBase
from app.models import Label, TaskLabel, Task
from app.schemas.label import LabelCreate, LabelUpdate

class CRUDLabel(CRUDBase[Label, LabelCreate, LabelUpdate]):
    """CRUD operations for Label model."""

    def get_multi_by_project(
        self, db: Session, *, project_id: int, skip: int = 0, limit: int = 100
    ) -> List[Label]:
        """Get labels for a specific project."""
        return (
            db.query(self.model)
            .filter(Label.project_id == project_id)
            .offset(skip)
            .limit(limit)
            .all()
        )

    def get_by_name(
        self, db: Session, *, name: str, project_id: int
    ) -> Optional[Label]:
        """Get a label by name within a project."""
        return (
            db.query(Label)
            .filter(
                Label.name == name,
                Label.project_id == project_id
            )
            .first()
        )

    def get_tasks(
        self, db: Session, *, label_id: int, skip: int = 0, limit: int = 100
    ) -> List[Task]:
        """Get all tasks with a specific label."""
        return (
            db.query(Task)
            .join(TaskLabel, Task.id == TaskLabel.task_id)
            .filter(TaskLabel.label_id == label_id)
            .offset(skip)
            .limit(limit)
            .all()
        )

    def get_task_count(self, db: Session, *, label_id: int) -> int:
        """Get the number of tasks with a specific label."""
        return (
            db.query(TaskLabel)
            .filter(TaskLabel.label_id == label_id)
            .count()
        )

    def create_with_project(
        self, db: Session, *, obj_in: LabelCreate, project_id: int
    ) -> Label:
        """Create a new label for a specific project."""
        # Check if a label with the same name already exists in the project
        existing_label = self.get_by_name(db, name=obj_in.name, project_id=project_id)
        if existing_label:
            return existing_label
            
        db_obj = Label(
            **obj_in.dict(),
            project_id=project_id
        )
        db.add(db_obj)
        db.commit()
        db.refresh(db_obj)
        return db_obj

    def update(
        self, db: Session, *, db_obj: Label, obj_in: LabelUpdate
    ) -> Label:
        """Update a label."""
        update_data = obj_in.dict(exclude_unset=True)
        
        # If name is being updated, check for duplicates in the same project
        if 'name' in update_data and update_data['name'] != db_obj.name:
            existing = self.get_by_name(
                db, 
                name=update_data['name'], 
                project_id=db_obj.project_id
            )
            if existing and existing.id != db_obj.id:
                raise ValueError("A label with this name already exists in the project")
        
        for field, value in update_data.items():
            setattr(db_obj, field, value)
        
        db.add(db_obj)
        db.commit()
        db.refresh(db_obj)
        return db_obj

    def is_used(self, db: Session, *, label_id: int) -> bool:
        """Check if a label is being used by any tasks."""
        return (
            db.query(TaskLabel)
            .filter(TaskLabel.label_id == label_id)
            .first()
            is not None
        )


# Create a singleton instance
label = CRUDLabel(Label)
