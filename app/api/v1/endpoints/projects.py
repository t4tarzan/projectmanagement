from typing import Any, List

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select

from app import crud, models, schemas
from app.core import deps
from app.core.config import settings

router = APIRouter()


@router.get("", response_model=List[schemas.ProjectInResponse])
async def read_projects(
    db: AsyncSession = Depends(deps.get_async_db),
    skip: int = 0,
    limit: int = 100,
    current_user: models.User = Depends(deps.get_current_user),
) -> Any:
    """
    Retrieve projects for current user.
    """
    if crud.user.is_superuser(current_user):
        # Admin can see all projects
        projects = await crud.project.get_multi(db, skip=skip, limit=limit)
    else:
        # Regular users can only see projects they're a member of
        projects = await crud.project.get_multi_by_member(
            db, user_id=current_user.id, skip=skip, limit=limit
        )
    return projects


@router.post("", response_model=schemas.ProjectInResponse, status_code=status.HTTP_201_CREATED)
async def create_project(
    *,
    db: AsyncSession = Depends(deps.get_async_db),
    project_in: schemas.ProjectCreate,
    current_user: models.User = Depends(deps.get_current_user),
) -> Any:
    """
    Create new project.
    """
    # Check if project with this name already exists for the user
    result = await db.execute(
        select(models.Project).where(
            models.Project.name == project_in.name,
            models.Project.owner_id == current_user.id
        )
    )
    existing_project = result.scalars().first()
    
    if existing_project:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="A project with this name already exists for this user.",
        )
    
    # Create the project
    project = await crud.project.create_with_owner(
        db=db, obj_in=project_in, owner_id=current_user.id
    )
    return project


@router.get("/{project_id}", response_model=schemas.ProjectDetail)
async def read_project(
    project_id: int,
    db: AsyncSession = Depends(deps.get_async_db),
    current_user: models.User = Depends(deps.get_current_user),
) -> Any:
    """
    Get project by ID.
    """
    project = await crud.project.get(db, id=project_id)
    if not project:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Project not found",
        )
    
    # Check if user has access to this project
    if not crud.user.is_superuser(current_user) and project.owner_id != current_user.id:
        # Check if user is a member of the project
        is_member = await crud.project_member.get_by_project_and_user(
            db, project_id=project_id, user_id=current_user.id
        )
        if not is_member:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Not enough permissions to access this project",
            )
    
    # Get project members
    members = await crud.project.get_members(db, project_id=project_id)
    
    # Get recent tasks
    recent_tasks = await crud.task.get_multi_by_project(
        db, project_id=project_id, limit=10
    )
    
    # Get task counts
    task_count = await db.scalar(
        select(func.count(models.Task.id)).where(
            models.Task.project_id == project_id
        )
    )
    
    completed_task_count = await db.scalar(
        select(func.count(models.Task.id)).where(
            models.Task.project_id == project_id,
            models.Task.status == schemas.TaskStatus.DONE
        )
    )
    
    return {
        **project.__dict__,
        "owner": project.owner,
        "members": members,
        "recent_tasks": recent_tasks,
        "task_count": task_count,
        "completed_task_count": completed_task_count,
        "member_count": len(members),
    }


@router.put("/{project_id}", response_model=schemas.ProjectInResponse)
async def update_project(
    *,
    db: AsyncSession = Depends(deps.get_async_db),
    project_id: int,
    project_in: schemas.ProjectUpdate,
    current_user: models.User = Depends(deps.get_current_user),
) -> Any:
    """
    Update a project.
    """
    project = await crud.project.get(db, id=project_id)
    if not project:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Project not found",
        )
    
    # Check if user has permission to update this project
    if not crud.user.is_superuser(current_user) and project.owner_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not enough permissions to update this project",
        )
    
    # Check if project with this name already exists for the user
    if project_in.name:
        result = await db.execute(
            select(models.Project).where(
                models.Project.name == project_in.name,
                models.Project.owner_id == current_user.id,
                models.Project.id != project_id
            )
        )
        existing_project = result.scalars().first()
        if existing_project:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="A project with this name already exists for this user.",
            )
    
    return await crud.project.update(db, db_obj=project, obj_in=project_in)


@router.delete("/{project_id}", response_model=schemas.ProjectInResponse)
async def delete_project(
    *,
    db: AsyncSession = Depends(deps.get_async_db),
    project_id: int,
    current_user: models.User = Depends(deps.get_current_user),
) -> Any:
    """
    Delete a project.
    """
    project = await crud.project.get(db, id=project_id)
    if not project:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Project not found",
        )
    
    # Check if user has permission to delete this project
    if not crud.user.is_superuser(current_user) and project.owner_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not enough permissions to delete this project",
        )
    
    return await crud.project.remove(db, id=project_id)


# Project Members Endpoints

@router.get("/{project_id}/members", response_model=List[schemas.ProjectMember])
async def get_project_members(
    project_id: int,
    db: AsyncSession = Depends(deps.get_async_db),
    current_user: models.User = Depends(deps.get_current_user),
) -> Any:
    """
    Get all members of a project.
    """
    # Check if project exists
    project = await crud.project.get(db, id=project_id)
    if not project:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Project not found",
        )
    
    # Check if user has access to this project
    if not crud.user.is_superuser(current_user) and project.owner_id != current_user.id:
        if not await crud.project_member.get_by_project_and_user(
            db, project_id=project_id, user_id=current_user.id
        ):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Not enough permissions",
            )
    
    return await crud.project.get_members(db, project_id=project_id)


@router.post("/{project_id}/members", response_model=schemas.ProjectMember, status_code=status.HTTP_201_CREATED)
async def add_project_member(
    *,
    db: AsyncSession = Depends(deps.get_async_db),
    project_id: int,
    member_in: schemas.ProjectMemberCreate,
    current_user: models.User = Depends(deps.get_current_user),
) -> Any:
    """
    Add a member to a project.
    """
    # Check if project exists
    project = await crud.project.get(db, id=project_id)
    if not project:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Project not found",
        )
    
    # Check if user is the owner or admin
    if project.owner_id != current_user.id and not crud.user.is_superuser(current_user):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not enough permissions to add members to this project",
        )
    
    # Check if user exists
    user = await crud.user.get(db, id=member_in.user_id)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found",
        )
    
    # Check if user is already a member
    if await crud.project_member.get_by_project_and_user(
        db, project_id=project_id, user_id=member_in.user_id
    ):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="User is already a member of this project",
        )
    
    return await crud.project_member.create_with_project_and_user(
        db, obj_in=member_in, project_id=project_id, user_id=member_in.user_id
    )


@router.put("/{project_id}/members/{user_id}", response_model=schemas.ProjectMember)
async def update_project_member(
    *,
    db: AsyncSession = Depends(deps.get_async_db),
    project_id: int,
    user_id: int,
    member_in: schemas.ProjectMemberUpdate,
    current_user: models.User = Depends(deps.get_current_user),
) -> Any:
    """
    Update a project member's role.
    """
    # Check if project exists
    project = await crud.project.get(db, id=project_id)
    if not project:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Project not found",
        )
    
    # Check if user has permission to update members
    if project.owner_id != current_user.id and not crud.user.is_superuser(current_user):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not enough permissions to update members in this project",
        )
    
    # Prevent changing the owner's role
    if project.owner_id == user_id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Cannot change the role of the project owner",
        )
    
    # Check if user is a member
    if not await crud.project_member.get_by_project_and_user(
        db, project_id=project_id, user_id=user_id
    ):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User is not a member of this project",
        )
    
    # Create a combined dictionary with the member_in data and the project_id
    update_data = member_in.dict()
    update_data.update({"project_id": project_id, "user_id": user_id})
    return await crud.project_member.update(db, obj_in=update_data)


@router.delete("/{project_id}/members/{user_id}", response_model=schemas.ProjectMember)
async def remove_project_member(
    *,
    db: AsyncSession = Depends(deps.get_async_db),
    project_id: int,
    user_id: int,
    current_user: models.User = Depends(deps.get_current_user),
) -> Any:
    """
    Remove a member from a project.
    """
    # Check if project exists
    project = await crud.project.get(db, id=project_id)
    if not project:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Project not found",
        )
    
    # Check if user has permission to remove members
    if project.owner_id != current_user.id and not crud.user.is_superuser(current_user):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not enough permissions to remove members from this project",
        )
    
    # Prevent removing the owner
    if project.owner_id == user_id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Cannot remove the project owner",
        )
    
    # Check if user is a member
    if not await crud.project_member.get_by_project_and_user(
        db, project_id=project_id, user_id=user_id
    ):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User is not a member of this project",
        )
    
    return await crud.project_member.remove(db, obj_in={"project_id": project_id, "user_id": user_id})
