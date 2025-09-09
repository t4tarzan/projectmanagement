from typing import List, Optional, Type, TypeVar

from sqlalchemy.orm import Session

from app.crud.base import CRUDBase
from app.models import Task, TaskLabel, User, Project, Label
from app.schemas.task import TaskCreate, TaskUpdate, TaskStatus

ModelType = TypeVar("ModelType", bound=Task)

class CRUDTask(CRUDBase[Task, TaskCreate, TaskUpdate]):
    """CRUD operations for Task model."""

    def get_multi_by_project(
        self, db: Session, *, project_id: int, skip: int = 0, limit: int = 100
    ) -> List[Task]:
        """Get tasks for a specific project."""
        return (
            db.query(self.model)
            .filter(Task.project_id == project_id)
            .offset(skip)
            .limit(limit)
            .all()
        )

    def get_multi_by_assignee(
        self, db: Session, *, assignee_id: int, skip: int = 0, limit: int = 100
    ) -> List[Task]:
        """Get tasks assigned to a specific user."""
        return (
            db.query(self.model)
            .filter(Task.assignee_id == assignee_id)
            .offset(skip)
            .limit(limit)
            .all()
        )

    def get_multi_by_reporter(
        self, db: Session, *, reporter_id: int, skip: int = 0, limit: int = 100
    ) -> List[Task]:
        """Get tasks reported by a specific user."""
        return (
            db.query(self.model)
            .filter(Task.reporter_id == reporter_id)
            .offset(skip)
            .limit(limit)
            .all()
        )

    def get_multi_by_status(
        self, db: Session, *, status: TaskStatus, skip: int = 0, limit: int = 100
    ) -> List[Task]:
        """Get tasks by status."""
        return (
            db.query(self.model)
            .filter(Task.status == status)
            .offset(skip)
            .limit(limit)
            .all()
        )

    def create_with_owner(
        self, db: Session, *, obj_in: TaskCreate, reporter_id: int
    ) -> Task:
        """Create a new task with the specified reporter."""
        # Extract label_ids before creating the task
        label_ids = obj_in.label_ids if hasattr(obj_in, 'label_ids') else []
        
        # Create the task
        db_obj = Task(
            **obj_in.dict(exclude={"label_ids"}),
            reporter_id=reporter_id,
        )
        db.add(db_obj)
        db.flush()  # Flush to get the task ID
        
        # Add labels to the task
        if label_ids:
            self._add_labels_to_task(db, task_id=db_obj.id, label_ids=label_ids)
        
        db.commit()
        db.refresh(db_obj)
        return db_obj

    def update(
        self, db: Session, *, db_obj: Task, obj_in: TaskUpdate
    ) -> Task:
        """Update a task, including its labels if provided."""
        # Handle labels if provided
        if hasattr(obj_in, 'label_ids') and obj_in.label_ids is not None:
            # Remove existing labels
            db.query(TaskLabel).filter(TaskLabel.task_id == db_obj.id).delete()
            
            # Add new labels
            if obj_in.label_ids:
                self._add_labels_to_task(db, task_id=db_obj.id, label_ids=obj_in.label_ids)
            
            # Remove label_ids from update data to avoid updating it directly
            update_data = obj_in.dict(exclude_unset=True, exclude={"label_ids"})
        else:
            update_data = obj_in.dict(exclude_unset=True)
        
        # Update task fields
        for field, value in update_data.items():
            setattr(db_obj, field, value)
        
        db.add(db_obj)
        db.commit()
        db.refresh(db_obj)
        return db_obj

    def _add_labels_to_task(
        self, db: Session, *, task_id: int, label_ids: List[int]
    ) -> None:
        """Add multiple labels to a task."""
        for label_id in label_ids:
            # Check if the label exists
            label = db.query(Label).filter(Label.id == label_id).first()
            if label:
                task_label = TaskLabel(task_id=task_id, label_id=label_id)
                db.add(task_label)

    def get_labels(
        self, db: Session, *, task_id: int, skip: int = 0, limit: int = 100
    ) -> List[Label]:
        """Get all labels for a task."""
        return (
            db.query(Label)
            .join(TaskLabel, Label.id == TaskLabel.label_id)
            .filter(TaskLabel.task_id == task_id)
            .offset(skip)
            .limit(limit)
            .all()
        )

    def add_label(
        self, db: Session, *, task_id: int, label_id: int
    ) -> Optional[TaskLabel]:
        """Add a label to a task."""
        # Check if the task and label exist
        task = db.query(Task).filter(Task.id == task_id).first()
        label = db.query(Label).filter(Label.id == label_id).first()
        
        if not task or not label:
            return None
        
        # Check if the label is already assigned
        task_label = (
            db.query(TaskLabel)
            .filter(
                TaskLabel.task_id == task_id,
                TaskLabel.label_id == label_id
            )
            .first()
        )
        
        if task_label:
            return task_label
        
        # Add the label
        task_label = TaskLabel(task_id=task_id, label_id=label_id)
        db.add(task_label)
        db.commit()
        db.refresh(task_label)
        return task_label

    def remove_label(
        self, db: Session, *, task_id: int, label_id: int
    ) -> Optional[TaskLabel]:
        """Remove a label from a task."""
        task_label = (
            db.query(TaskLabel)
            .filter(
                TaskLabel.task_id == task_id,
                TaskLabel.label_id == label_id
            )
            .first()
        )
        
        if task_label:
            db.delete(task_label)
            db.commit()
        
        return task_label

    def get_tasks_due_soon(
        self, db: Session, *, days: int = 7, skip: int = 0, limit: int = 100
    ) -> List[Task]:
        """Get tasks that are due within the specified number of days."""
        from datetime import datetime, timedelta
        
        today = datetime.utcnow().date()
        due_date = today + timedelta(days=days)
        
        return (
            db.query(Task)
            .filter(
                Task.due_date.isnot(None),
                Task.due_date >= today,
                Task.due_date <= due_date
            )
            .order_by(Task.due_date)
            .offset(skip)
            .limit(limit)
            .all()
        )


# Create a singleton instance
task = CRUDTask(Task)
