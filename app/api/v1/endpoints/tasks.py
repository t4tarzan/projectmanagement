from typing import Any, List, Optional

from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session

from app import crud, models, schemas
from app.core import deps
from app.core.config import settings

router = APIRouter()


@router.get("", response_model=List[schemas.TaskInResponse])
def read_tasks(
    db: Session = Depends(deps.get_db),
    skip: int = 0,
    limit: int = 100,
    project_id: Optional[int] = None,
    assignee_id: Optional[int] = None,
    reporter_id: Optional[int] = None,
    status: Optional[schemas.TaskStatus] = None,
    priority: Optional[schemas.TaskPriority] = None,
    due_soon: Optional[bool] = None,
    current_user: models.User = Depends(deps.get_current_user),
) -> Any:
    """
    Retrieve tasks with optional filtering.
    """
    # Start with base query
    query = db.query(models.Task)
    
    # Apply filters
    if project_id is not None:
        # Check if user has access to the project
        if not crud.project.is_member(db, project_id=project_id, user_id=current_user.id):
            if not crud.user.is_superuser(current_user):
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail="Not enough permissions to access this project",
                )
        query = query.filter(models.Task.project_id == project_id)
    
    if assignee_id is not None:
        # Users can only see their own assigned tasks unless they're admins
        if current_user.id != assignee_id and not crud.user.is_superuser(current_user):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Not enough permissions to view tasks assigned to other users",
            )
        query = query.filter(models.Task.assignee_id == assignee_id)
    
    if reporter_id is not None:
        # Users can only see tasks they've reported unless they're admins
        if current_user.id != reporter_id and not crud.user.is_superuser(current_user):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Not enough permissions to view tasks reported by other users",
            )
        query = query.filter(models.Task.reporter_id == reporter_id)
    
    if status is not None:
        query = query.filter(models.Task.status == status)
    
    if priority is not None:
        query = query.filter(models.Task.priority == priority)
    
    if due_soon:
        from datetime import datetime, timedelta
        due_date = datetime.utcnow() + timedelta(days=7)
        query = query.filter(
            models.Task.due_date.isnot(None),
            models.Task.due_date <= due_date,
            models.Task.status != schemas.TaskStatus.DONE
        )
    
    # If no project filter is applied, filter by projects the user has access to
    if project_id is None and not crud.user.is_superuser(current_user):
        # Get project IDs where user is a member
        project_memberships = (
            db.query(models.ProjectMember.project_id)
            .filter(models.ProjectMember.user_id == current_user.id)
            .subquery()
        )
        query = query.filter(
            (models.Task.project_id.in_(project_memberships)) |
            (models.Task.reporter_id == current_user.id) |
            (models.Task.assignee_id == current_user.id)
        )
    
    # Apply pagination
    tasks = query.offset(skip).limit(limit).all()
    return tasks


@router.post("", response_model=schemas.TaskInResponse)
def create_task(
    *,
    db: Session = Depends(deps.get_db),
    task_in: schemas.TaskCreate,
    current_user: models.User = Depends(deps.get_current_user),
) -> Any:
    """
    Create new task.
    """
    # Check if project exists and user has access
    project = crud.project.get(db, id=task_in.project_id)
    if not project:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Project not found",
        )
    
    if not crud.project.is_member(db, project_id=task_in.project_id, user_id=current_user.id):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not enough permissions to create tasks in this project",
        )
    
    # Check if assignee is a member of the project
    if task_in.assignee_id:
        if not crud.project.is_member(db, project_id=task_in.project_id, user_id=task_in.assignee_id):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Assignee must be a member of the project",
            )
    
    # Check if labels exist and belong to the project
    if hasattr(task_in, 'label_ids') and task_in.label_ids:
        for label_id in task_in.label_ids:
            label = crud.label.get(db, id=label_id)
            if not label or label.project_id != task_in.project_id:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=f"Label with ID {label_id} not found or doesn't belong to the project",
                )
    
    return crud.task.create_with_owner(
        db=db, obj_in=task_in, reporter_id=current_user.id
    )


@router.get("/{task_id}", response_model=schemas.TaskDetail)
def read_task(
    task_id: int,
    db: Session = Depends(deps.get_db),
    current_user: models.User = Depends(deps.get_current_user),
) -> Any:
    """
    Get task by ID.
    """
    task = crud.task.get(db, id=task_id)
    if not task:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Task not found",
        )
    
    # Check if user has access to the task's project
    if not crud.project.is_member(db, project_id=task.project_id, user_id=current_user.id):
        if not crud.user.is_superuser(current_user):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Not enough permissions to access this task",
            )
    
    # Get task details
    task_dict = {**task.__dict__}
    
    # Get reporter and assignee
    task_dict["reporter"] = task.reporter
    task_dict["assignee"] = task.assignee if task.assignee_id else None
    
    # Get project
    task_dict["project"] = task.project
    
    # Get labels
    task_dict["labels"] = crud.task.get_labels(db, task_id=task_id)
    
    # Get comments
    comments = crud.comment.get_multi_by_task(db, task_id=task_id)
    task_dict["comments"] = comments
    
    return task_dict


@router.put("/{task_id}", response_model=schemas.TaskInResponse)
def update_task(
    *,
    db: Session = Depends(deps.get_db),
    task_id: int,
    task_in: schemas.TaskUpdate,
    current_user: models.User = Depends(deps.get_current_user),
) -> Any:
    """
    Update a task.
    """
    task = crud.task.get(db, id=task_id)
    if not task:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Task not found",
        )
    
    # Check if user has permission to update the task
    if not crud.project.is_admin(db, project_id=task.project_id, user_id=current_user.id):
        # Only allow assignee or reporter to update the task
        if task.assignee_id != current_user.id and task.reporter_id != current_user.id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Not enough permissions to update this task",
            )
    
    # Check if project is being changed
    if task_in.project_id is not None and task_in.project_id != task.project_id:
        # Check if user has access to the new project
        if not crud.project.is_member(db, project_id=task_in.project_id, user_id=current_user.id):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Not enough permissions to move task to the specified project",
            )
        
        # If assignee is set, check if they're a member of the new project
        if task_in.assignee_id and not crud.project.is_member(
            db, project_id=task_in.project_id, user_id=task_in.assignee_id
        ):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Assignee must be a member of the target project",
            )
    
    # Check if assignee is being changed
    if task_in.assignee_id is not None and task_in.assignee_id != task.assignee_id:
        # Check if new assignee is a member of the project
        if not crud.project.is_member(
            db, project_id=task.project_id, user_id=task_in.assignee_id
        ):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Assignee must be a member of the project",
            )
    
    # Check if labels are being updated
    if hasattr(task_in, 'label_ids') and task_in.label_ids is not None:
        # Verify all labels belong to the project
        for label_id in task_in.label_ids:
            label = crud.label.get(db, id=label_id)
            if not label or label.project_id != task.project_id:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=f"Label with ID {label_id} not found or doesn't belong to the project",
                )
    
    return crud.task.update(db, db_obj=task, obj_in=task_in)


@router.delete("/{task_id}", response_model=schemas.TaskInResponse)
def delete_task(
    *,
    db: Session = Depends(deps.get_db),
    task_id: int,
    current_user: models.User = Depends(deps.get_current_user),
) -> Any:
    """
    Delete a task.
    """
    task = crud.task.get(db, id=task_id)
    if not task:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Task not found",
        )
    
    # Check if user has permission to delete the task
    if not crud.project.is_admin(db, project_id=task.project_id, user_id=current_user.id):
        # Only allow reporter to delete the task
        if task.reporter_id != current_user.id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Not enough permissions to delete this task",
            )
    
    return crud.task.remove(db, id=task_id)


# Task Labels Endpoints

@router.get("/{task_id}/labels", response_model=List[schemas.LabelInResponse])
def get_task_labels(
    task_id: int,
    db: Session = Depends(deps.get_db),
    current_user: models.User = Depends(deps.get_current_user),
) -> Any:
    """
    Get all labels for a task.
    """
    # Check if task exists and user has access
    task = crud.task.get(db, id=task_id)
    if not task:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Task not found",
        )
    
    if not crud.project.is_member(db, project_id=task.project_id, user_id=current_user.id):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not enough permissions to access this task",
        )
    
    return crud.task.get_labels(db, task_id=task_id)


@router.post("/{task_id}/labels/{label_id}", response_model=schemas.LabelInResponse)
def add_label_to_task(
    *,
    db: Session = Depends(deps.get_db),
    task_id: int,
    label_id: int,
    current_user: models.User = Depends(deps.get_current_user),
) -> Any:
    """
    Add a label to a task.
    """
    # Check if task exists and user has access
    task = crud.task.get(db, id=task_id)
    if not task:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Task not found",
        )
    
    if not crud.project.is_member(db, project_id=task.project_id, user_id=current_user.id):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not enough permissions to update this task",
        )
    
    # Check if label exists and belongs to the same project
    label = crud.label.get(db, id=label_id)
    if not label or label.project_id != task.project_id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Label not found or doesn't belong to the task's project",
        )
    
    # Add label to task
    task_label = crud.task.add_label(db, task_id=task_id, label_id=label_id)
    if not task_label:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Failed to add label to task",
        )
    
    return label


@router.delete("/{task_id}/labels/{label_id}", response_model=schemas.LabelInResponse)
def remove_label_from_task(
    *,
    db: Session = Depends(deps.get_db),
    task_id: int,
    label_id: int,
    current_user: models.User = Depends(deps.get_current_user),
) -> Any:
    """
    Remove a label from a task.
    """
    # Check if task exists and user has access
    task = crud.task.get(db, id=task_id)
    if not task:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Task not found",
        )
    
    if not crud.project.is_member(db, project_id=task.project_id, user_id=current_user.id):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not enough permissions to update this task",
        )
    
    # Check if label exists and belongs to the same project
    label = crud.label.get(db, id=label_id)
    if not label or label.project_id != task.project_id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Label not found or doesn't belong to the task's project",
        )
    
    # Remove label from task
    task_label = crud.task.remove_label(db, task_id=task_id, label_id=label_id)
    if not task_label:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Label not found on task",
        )
    
    return label
