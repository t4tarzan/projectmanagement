from typing import Any, List

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app import crud, models, schemas
from app.core import deps

router = APIRouter()


@router.get("", response_model=List[schemas.CommentInResponse])
def read_comments(
    db: Session = Depends(deps.get_db),
    skip: int = 0,
    limit: int = 100,
    task_id: int = None,
    author_id: int = None,
    current_user: models.User = Depends(deps.get_current_user),
) -> Any:
    """
    Retrieve comments with optional filtering.
    """
    if task_id is not None:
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
                detail="Not enough permissions to access comments for this task",
            )
        
        return crud.comment.get_multi_by_task(db, task_id=task_id, skip=skip, limit=limit)
    
    if author_id is not None:
        # Users can only see their own comments unless they're admins
        if current_user.id != author_id and not crud.user.is_superuser(current_user):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Not enough permissions to view comments by other users",
            )
        
        return crud.comment.get_multi_by_author(db, author_id=author_id, skip=skip, limit=limit)
    
    # If no filters are provided, return all comments the user has access to
    if crud.user.is_superuser(current_user):
        return crud.comment.get_multi(db, skip=skip, limit=limit)
    else:
        # Get all tasks where user is a member of the project or is the reporter/assignee
        from sqlalchemy import or_
        from app.models import ProjectMember, Task
        
        # Get project IDs where user is a member
        project_memberships = (
            db.query(ProjectMember.project_id)
            .filter(ProjectMember.user_id == current_user.id)
            .subquery()
        )
        
        # Get task IDs where user has access
        accessible_tasks = (
            db.query(Task.id)
            .filter(
                or_(
                    Task.project_id.in_(project_memberships),
                    Task.reporter_id == current_user.id,
                    Task.assignee_id == current_user.id
                )
            )
            .subquery()
        )
        
        # Get comments for accessible tasks
        comments = (
            db.query(models.Comment)
            .filter(models.Comment.task_id.in_(accessible_tasks))
            .order_by(models.Comment.created_at.desc())
            .offset(skip)
            .limit(limit)
            .all()
        )
        
        return comments


@router.post("", response_model=schemas.CommentInResponse)
def create_comment(
    *,
    db: Session = Depends(deps.get_db),
    comment_in: schemas.CommentCreate,
    current_user: models.User = Depends(deps.get_current_user),
) -> Any:
    """
    Create new comment.
    """
    # Check if task exists and user has access
    task = crud.task.get(db, id=comment_in.task_id)
    if not task:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Task not found",
        )
    
    if not crud.project.is_member(db, project_id=task.project_id, user_id=current_user.id):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not enough permissions to comment on this task",
        )
    
    return crud.comment.create_with_author(
        db=db, obj_in=comment_in, author_id=current_user.id
    )


@router.get("/{comment_id}", response_model=schemas.CommentInResponse)
def read_comment(
    comment_id: int,
    db: Session = Depends(deps.get_db),
    current_user: models.User = Depends(deps.get_current_user),
) -> Any:
    """
    Get comment by ID.
    """
    comment = crud.comment.get(db, id=comment_id)
    if not comment:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Comment not found",
        )
    
    # Check if user has access to the comment's task
    task = crud.task.get(db, id=comment.task_id)
    if not task:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Task not found",
        )
    
    if not crud.project.is_member(db, project_id=task.project_id, user_id=current_user.id):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not enough permissions to access this comment",
        )
    
    # Add author and task details to the response
    comment_dict = {**comment.__dict__}
    comment_dict["author"] = comment.author
    comment_dict["task"] = task
    
    return comment_dict


@router.put("/{comment_id}", response_model=schemas.CommentInResponse)
def update_comment(
    *,
    db: Session = Depends(deps.get_db),
    comment_id: int,
    comment_in: schemas.CommentUpdate,
    current_user: models.User = Depends(deps.get_current_user),
) -> Any:
    """
    Update a comment.
    """
    comment = crud.comment.get(db, id=comment_id)
    if not comment:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Comment not found",
        )
    
    # Check if user is the author of the comment
    if comment.author_id != current_user.id:
        # Check if user is an admin of the project
        task = crud.task.get(db, id=comment.task_id)
        if not task or not crud.project.is_admin(db, project_id=task.project_id, user_id=current_user.id):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Not enough permissions to update this comment",
            )
    
    return crud.comment.update(db, db_obj=comment, obj_in=comment_in)


@router.delete("/{comment_id}", response_model=schemas.CommentInResponse)
def delete_comment(
    *,
    db: Session = Depends(deps.get_db),
    comment_id: int,
    current_user: models.User = Depends(deps.get_current_user),
) -> Any:
    """
    Delete a comment.
    """
    comment = crud.comment.get(db, id=comment_id)
    if not comment:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Comment not found",
        )
    
    # Get the task to check project permissions
    task = crud.task.get(db, id=comment.task_id)
    if not task:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Task not found",
        )
    
    # Check if user is the author of the comment or an admin of the project
    is_author = comment.author_id == current_user.id
    is_admin = crud.project.is_admin(db, project_id=task.project_id, user_id=current_user.id)
    
    if not is_author and not is_admin:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not enough permissions to delete this comment",
        )
    
    # Create a copy of the comment before deletion for the response
    comment_dict = {**comment.__dict__}
    comment_dict["author"] = comment.author
    comment_dict["task"] = task
    
    # Delete the comment
    crud.comment.remove(db, id=comment_id)
    
    return comment_dict
