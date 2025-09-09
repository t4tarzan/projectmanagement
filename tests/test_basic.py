"""Basic test file to verify the test setup is working correctly."""
import pytest
from fastapi import status
from httpx import AsyncClient

# Import all models to ensure they are registered with SQLAlchemy
from app.models.user import User
from app.models.project import Project
from app.models.task import Task
from app.models.comment import Comment

# Import Base to ensure all models are registered
from app.db.base_class import Base

# Make sure all models are imported and registered with SQLAlchemy
# This is necessary for table creation
__all__ = ["User", "Project", "Task", "Comment", "Base"]

@pytest.mark.asyncio
async def test_health_check(async_client: AsyncClient):
    """Test the health check endpoint."""
    # The health check endpoint is at /health (not under /api/v1)
    # Try with and without trailing slash to handle potential redirects
    response = await async_client.get("/health/", follow_redirects=True)
    
    # The endpoint should return 200 OK with a status field
    assert response.status_code == status.HTTP_200_OK, \
        f"Health check failed with status {response.status_code}: {response.text}"
    
    # Check the response structure
    data = response.json()
    assert isinstance(data, dict), f"Expected a JSON object, got {type(data)}"
    assert "status" in data, f"Response missing 'status' field: {data}"

@pytest.mark.asyncio
async def test_create_and_get_user(async_client: AsyncClient, user_data: dict):
    """Test creating and retrieving a user."""
    # Create a new user
    response = await async_client.post(
        "/api/v1/auth/register/",  # Add trailing slash
        json=user_data,
        follow_redirects=True
    )
    assert response.status_code == status.HTTP_201_CREATED, f"Failed to create user: {response.text}"
    
    # Extract the user ID from the response
    user_data = response.json()
    user_id = user_data.get("id")
    
    if not user_id:
        pytest.fail(f"User ID not found in response: {user_data}")
    
    # Get the created user
    response = await async_client.get(f"/api/v1/users/{user_id}/", follow_redirects=True)
    assert response.status_code == status.HTTP_200_OK, f"Failed to get user: {response.text}"
    assert response.json()["email"] == user_data["email"]
    
    # Get auth token to access protected endpoint
    response = await async_client.post(
        "/api/v1/auth/login/access-token",
        data={
            "username": user_data["email"],
            "password": user_data["password"]
        },
        headers={"Content-Type": "application/x-www-form-urlencoded"}
    )
    assert response.status_code == status.HTTP_200_OK, f"Failed to get auth token: {response.text}"
    token = response.json()["access_token"]
    
    # Test getting the created user with auth
    response = await async_client.get(
        f"/api/v1/users/{user['id']}",
        headers={"Authorization": f"Bearer {token}"}
    )
    assert response.status_code == status.HTTP_200_OK, f"Failed to get user: {response.text}"
    user_data = response.json()
    assert user_data["email"] == user["email"], f"Unexpected user data: {user_data}"

@pytest.mark.asyncio
async def test_create_project(async_client: AsyncClient, user_data: dict, project_data: dict):
    """Test creating a project."""
    # First, create a user and get an access token
    response = await async_client.post(
        "/api/v1/auth/register/",  # Add trailing slash
        json=user_data,
        follow_redirects=True
    )
    assert response.status_code == status.HTTP_201_CREATED, f"Failed to create user: {response.text}"
    
    # Get access token
    response = await async_client.post(
        "/api/v1/auth/login/access-token/",  # Add trailing slash
        data={
            "username": user_data["email"],
            "password": user_data["password"]
        },
        headers={"Content-Type": "application/x-www-form-urlencoded"},
        follow_redirects=True
    )
    assert response.status_code == status.HTTP_200_OK, f"Failed to get access token: {response.text}"
    
    # Extract the access token
    token_data = response.json()
    if "access_token" not in token_data:
        pytest.fail(f"Access token not found in response: {token_data}")
    
    token = token_data["access_token"]
    
    # Create a project
    response = await async_client.post(
        "/api/v1/projects/",  # Add trailing slash
        json=project_data,
        headers={"Authorization": f"Bearer {token}"},
        follow_redirects=True
    )
    assert response.status_code == status.HTTP_201_CREATED, f"Failed to create project: {response.text}"
    
    project = response.json()
    assert project["name"] == project_data["name"]
    assert project["description"] == project_data["description"]
    assert "id" in project
    
    # Get the created project
    response = await async_client.get(
        f"/api/v1/projects/{project['id']}",
        headers={
            "Authorization": f"Bearer {token}",
            "Accept": "application/json"
        }
    )
    assert response.status_code == status.HTTP_200_OK, f"Failed to get project: {response.text}"
    assert response.json()["name"] == project_data["name"]
