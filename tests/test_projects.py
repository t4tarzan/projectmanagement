import pytest
from fastapi import status
from fastapi.testclient import TestClient
from sqlalchemy.ext.asyncio import AsyncSession

from app import crud
from app.core.security import get_password_hash
from app.models.user import User
from app.schemas.user import UserCreate
from app.schemas.project import ProjectCreate, ProjectUpdate

pytestmark = pytest.mark.asyncio


class TestProjects:
    async def test_create_project(self, client: TestClient, db: AsyncSession, user_data: dict):
        """Test creating a new project."""
        # Create a user
        user_in = UserCreate(
            email=user_data["email"],
            password=user_data["password"],
            full_name=user_data["full_name"]
        )
        user = await crud.user.create(db, obj_in=user_in)
        
        # Login to get token
        login_data = {
            "username": user_data["email"],
            "password": user_data["password"],
        }
        response = client.post(
            "/api/v1/auth/login/access-token",
            data=login_data,
            headers={"Content-Type": "application/x-www-form-urlencoded"}
        )
        token = response.json()["access_token"]
        
        # Create project
        project_data = {
            "name": "Test Project",
            "description": "A test project"
        }
        response = client.post(
            "/api/v1/projects/",
            json=project_data,
            headers={"Authorization": f"Bearer {token}"}
        )
        
        assert response.status_code == status.HTTP_201_CREATED
        data = response.json()
        assert data["name"] == project_data["name"]
        assert data["description"] == project_data["description"]
        assert data["owner_id"] == user.id
        assert "id" in data
        
        # Verify project was created in the database
        project = await crud.project.get(db, id=data["id"])
        assert project is not None
        assert project.name == project_data["name"]
        assert project.owner_id == user.id

    async def test_get_project(self, client: TestClient, db: AsyncSession, user_data: dict):
        """Test retrieving a project by ID."""
        # Create a user and project
        user_in = UserCreate(
            email=user_data["email"],
            password=user_data["password"],
            full_name=user_data["full_name"]
        )
        user = await crud.user.create(db, obj_in=user_in)
        
        project_in = ProjectCreate(
            name="Test Project",
            description="A test project"
        )
        project = await crud.project.create_with_owner(db, obj_in=project_in, owner_id=user.id)
        
        # Login
        login_data = {
            "username": user_data["email"],
            "password": user_data["password"],
        }
        response = client.post(
            "/api/v1/auth/login/access-token",
            data=login_data,
            headers={"Content-Type": "application/x-www-form-urlencoded"}
        )
        token = response.json()["access_token"]
        
        # Get project
        response = client.get(
            f"/api/v1/projects/{project.id}",
            headers={"Authorization": f"Bearer {token}"}
        )
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert data["id"] == project.id
        assert data["name"] == project.name
        assert data["owner_id"] == user.id

    async def test_update_project(self, client: TestClient, db: AsyncSession, user_data: dict):
        """Test updating a project."""
        # Create a user and project
        user_in = UserCreate(
            email=user_data["email"],
            password=user_data["password"],
            full_name=user_data["full_name"]
        )
        user = await crud.user.create(db, obj_in=user_in)
        
        project_in = ProjectCreate(
            name="Test Project",
            description="A test project"
        )
        project = await crud.project.create_with_owner(db, obj_in=project_in, owner_id=user.id)
        
        # Login
        login_data = {
            "username": user_data["email"],
            "password": user_data["password"],
        }
        response = client.post(
            "/api/v1/auth/login/access-token",
            data=login_data,
            headers={"Content-Type": "application/x-www-form-urlencoded"}
        )
        token = response.json()["access_token"]
        
        # Update project
        update_data = {
            "name": "Updated Project Name",
            "description": "Updated description"
        }
        response = client.put(
            f"/api/v1/projects/{project.id}",
            json=update_data,
            headers={"Authorization": f"Bearer {token}"}
        )
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert data["id"] == project.id
        assert data["name"] == update_data["name"]
        assert data["description"] == update_data["description"]
        
        # Verify update in database
        updated_project = await crud.project.get(db, id=project.id)
        assert updated_project.name == update_data["name"]
        assert updated_project.description == update_data["description"]

    async def test_delete_project(self, client: TestClient, db: AsyncSession, user_data: dict):
        """Test deleting a project."""
        # Create a user and project
        user_in = UserCreate(
            email=user_data["email"],
            password=user_data["password"],
            full_name=user_data["full_name"]
        )
        user = await crud.user.create(db, obj_in=user_in)
        
        project_in = ProjectCreate(
            name="Test Project",
            description="A test project"
        )
        project = await crud.project.create_with_owner(db, obj_in=project_in, owner_id=user.id)
        
        # Login
        login_data = {
            "username": user_data["email"],
            "password": user_data["password"],
        }
        response = client.post(
            "/api/v1/auth/login/access-token",
            data=login_data,
            headers={"Content-Type": "application/x-www-form-urlencoded"}
        )
        token = response.json()["access_token"]
        
        # Delete project
        response = client.delete(
            f"/api/v1/projects/{project.id}",
            headers={"Authorization": f"Bearer {token}"}
        )
        
        assert response.status_code == status.HTTP_204_NO_CONTENT
        
        # Verify deletion
        deleted_project = await crud.project.get(db, id=project.id)
        assert deleted_project is None

    async def test_list_projects(self, client: TestClient, db: AsyncSession, user_data: dict):
        """Test listing projects."""
        # Create a user and projects
        user_in = UserCreate(
            email=user_data["email"],
            password=user_data["password"],
            full_name=user_data["full_name"]
        )
        user = await crud.user.create(db, obj_in=user_in)
        
        # Create multiple projects
        for i in range(5):
            project_in = ProjectCreate(
                name=f"Test Project {i}",
                description=f"Test project {i} description"
            )
            await crud.project.create_with_owner(db, obj_in=project_in, owner_id=user.id)
        
        # Login
        login_data = {
            "username": user_data["email"],
            "password": user_data["password"],
        }
        response = client.post(
            "/api/v1/auth/login/access-token",
            data=login_data,
            headers={"Content-Type": "application/x-www-form-urlencoded"}
        )
        token = response.json()["access_token"]
        
        # List projects
        response = client.get(
            "/api/v1/projects/",
            headers={"Authorization": f"Bearer {token}"}
        )
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert len(data) == 5
        
        # Test pagination
        response = client.get(
            "/api/v1/projects/?skip=2&limit=2",
            headers={"Authorization": f"Bearer {token}"}
        )
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert len(data) == 2

    async def test_add_project_member(self, client: TestClient, db: AsyncSession, user_data: dict):
        """Test adding a member to a project."""
        # Create owner user
        owner_in = UserCreate(
            email=user_data["email"],
            password=user_data["password"],
            full_name=user_data["full_name"]
        )
        owner = await crud.user.create(db, obj_in=owner_in)
        
        # Create member user
        member_in = UserCreate(
            email="member@example.com",
            password="testpassword123",
            full_name="Test Member"
        )
        member = await crud.user.create(db, obj_in=member_in)
        
        # Create project
        project_in = ProjectCreate(
            name="Test Project",
            description="A test project"
        )
        project = await crud.project.create_with_owner(db, obj_in=project_in, owner_id=owner.id)
        
        # Login as owner
        login_data = {
            "username": user_data["email"],
            "password": user_data["password"],
        }
        response = client.post(
            "/api/v1/auth/login/access-token",
            data=login_data,
            headers={"Content-Type": "application/x-www-form-urlencoded"}
        )
        token = response.json()["access_token"]
        
        # Add member to project
        response = client.post(
            f"/api/v1/projects/{project.id}/members/",
            json={"user_id": member.id, "role": "member"},
            headers={"Authorization": f"Bearer {token}"}
        )
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert data["user_id"] == member.id
        assert data["project_id"] == project.id
        assert data["role"] == "member"
        
        # Verify member was added in the database
        members = await crud.project.get_members(db, project_id=project.id)
        assert len(members) == 1
        assert members[0].user_id == member.id
