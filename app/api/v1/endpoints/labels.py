from typing import Any, List

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app import crud, models, schemas
from app.core import deps

router = APIRouter()


@router.get("", response_model=List[schemas.LabelInResponse])
def read_labels(
    db: Session = Depends(deps.get_db),
    project_id: int = None,
    skip: int = 0,
    limit: int = 100,
    current_user: models.User = Depends(deps.get_current_user),
) -> Any:
    """
    Retrieve labels, optionally filtered by project.
    """
    if project_id is not None:
        # Check if project exists and user has access
        project = crud.project.get(db, id=project_id)
        if not project:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Project not found",
            )
        
        if not crud.project.is_member(db, project_id=project_id, user_id=current_user.id):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Not enough permissions to access labels for this project",
            )
        
        return crud.label.get_multi_by_project(
            db, project_id=project_id, skip=skip, limit=limit
        )
    
    # If no project_id is provided, return all labels the user has access to
    if crud.user.is_superuser(current_user):
        # Admin can see all labels
        return crud.label.get_multi(db, skip=skip, limit=limit)
    else:
        # Regular users can only see labels from projects they're a member of
        from app.models import ProjectMember
        
        # Get project IDs where user is a member
        project_memberships = (
            db.query(ProjectMember.project_id)
            .filter(ProjectMember.user_id == current_user.id)
            .subquery()
        )
        
        # Get labels from those projects
        labels = (
            db.query(models.Label)
            .filter(models.Label.project_id.in_(project_memberships))
            .offset(skip)
            .limit(limit)
            .all()
        )
        
        return labels


@router.post("", response_model=schemas.LabelInResponse)
def create_label(
    *,
    db: Session = Depends(deps.get_db),
    label_in: schemas.LabelCreate,
    current_user: models.User = Depends(deps.get_current_user),
) -> Any:
    """
    Create new label.
    """
    # Check if project exists and user has access
    project = crud.project.get(db, id=label_in.project_id)
    if not project:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Project not found",
        )
    
    # Only project admins and the owner can create labels
    if not crud.project.is_admin(db, project_id=label_in.project_id, user_id=current_user.id) and \
       project.owner_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not enough permissions to create labels in this project",
        )
    
    # Check if label with this name already exists in the project
    existing_label = crud.label.get_by_name(
        db, name=label_in.name, project_id=label_in.project_id
    )
    if existing_label:
        return existing_label
    
    return crud.label.create_with_project(
        db=db, obj_in=label_in, project_id=label_in.project_id
    )


@router.get("/{label_id}", response_model=schemas.LabelInResponse)
def read_label(
    label_id: int,
    db: Session = Depends(deps.get_db),
    current_user: models.User = Depends(deps.get_current_user),
) -> Any:
    """
    Get label by ID.
    """
    label = crud.label.get(db, id=label_id)
    if not label:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Label not found",
        )
    
    # Check if user has access to the label's project
    if not crud.project.is_member(db, project_id=label.project_id, user_id=current_user.id):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not enough permissions to access this label",
        )
    
    # Add task count to the response
    task_count = crud.label.get_task_count(db, label_id=label_id)
    label_dict = {**label.__dict__}
    label_dict["task_count"] = task_count
    
    return label_dict


@router.put("/{label_id}", response_model=schemas.LabelInResponse)
def update_label(
    *,
    db: Session = Depends(deps.get_db),
    label_id: int,
    label_in: schemas.LabelUpdate,
    current_user: models.User = Depends(deps.get_current_user),
) -> Any:
    """
    Update a label.
    """
    label = crud.label.get(db, id=label_id)
    if not label:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Label not found",
        )
    
    # Check if user has permission to update the label
    if not crud.project.is_admin(db, project_id=label.project_id, user_id=current_user.id) and \
       not crud.user.is_superuser(current_user):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not enough permissions to update this label",
        )
    
    # Check if name is being changed and if it already exists in the project
    if label_in.name and label_in.name != label.name:
        existing_label = crud.label.get_by_name(
            db, name=label_in.name, project_id=label.project_id
        )
        if existing_label:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="A label with this name already exists in the project",
            )
    
    return crud.label.update(db, db_obj=label, obj_in=label_in)


@router.delete("/{label_id}", response_model=schemas.LabelInResponse)
def delete_label(
    *,
    db: Session = Depends(deps.get_db),
    label_id: int,
    current_user: models.User = Depends(deps.get_current_user),
) -> Any:
    """
    Delete a label.
    """
    label = crud.label.get(db, id=label_id)
    if not label:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Label not found",
        )
    
    # Check if user has permission to delete the label
    if not crud.project.is_admin(db, project_id=label.project_id, user_id=current_user.id) and \
       not crud.user.is_superuser(current_user):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not enough permissions to delete this label",
        )
    
    # Check if label is being used by any tasks
    if crud.label.is_used(db, label_id=label_id):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Cannot delete a label that is being used by tasks",
        )
    
    # Create a copy of the label before deletion for the response
    label_dict = {**label.__dict__}
    
    # Delete the label
    crud.label.remove(db, id=label_id)
    
    return label_dict
