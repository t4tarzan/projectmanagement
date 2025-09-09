import pytest
from fastapi import status
from fastapi.testclient import TestClient
from httpx import AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession

from app import crud
from app.core.security import get_password_hash
from app.models.user import User
from app.schemas.user import UserCreate

pytestmark = pytest.mark.asyncio


class TestAuth:
    async def test_register_user(self, async_client: AsyncClient, db: AsyncSession, user_data: dict):
        """Test user registration with valid data."""
        response = await async_client.post(
            "/auth/register",
            json=user_data,
        )
        
        assert response.status_code == status.HTTP_201_CREATED
        data = response.json()
        assert data["email"] == user_data["email"]
        assert "id" in data
        assert "hashed_password" not in data
        
        # Verify user was created in the database
        user = await crud.user.get_by_email(db, email=user_data["email"])
        assert user is not None
        assert user.email == user_data["email"]
        assert user.full_name == user_data["full_name"]
        assert user.is_active is True
        assert user.is_superuser is False

    async def test_register_existing_user(self, async_client: AsyncClient, db: AsyncSession, user_data: dict):
        """Test registration with an already registered email."""
        # Create a user first
        user_in = UserCreate(**user_data)
        await crud.user.create(db, obj_in=user_in)
        await db.commit()
        
        # Try to create the same user again
        response = await async_client.post(
            "/auth/register",
            json=user_data,
        )
        
        assert response.status_code == status.HTTP_400_BAD_REQUEST
        assert "already exists in the system" in response.json()["detail"]

    async def test_login_success(self, async_client: AsyncClient, db: AsyncSession, user_data: dict):
        """Test successful login with correct credentials."""
        # Create a user first
        user_in = UserCreate(
            email=user_data["email"],
            password=user_data["password"],
            full_name=user_data["full_name"]
        )
        await crud.user.create(db, obj_in=user_in)
        await db.commit()
        
        # Test login
        login_data = {
            "username": user_data["email"],
            "password": user_data["password"],
        }
        response = await async_client.post(
            "/auth/login/access-token",
            data=login_data,
            headers={"Content-Type": "application/x-www-form-urlencoded"}
        )
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert "access_token" in data
        assert "token_type" in data
        assert data["token_type"] == "bearer"

    async def test_login_incorrect_password(self, async_client: AsyncClient, db: AsyncSession, user_data: dict):
        """Test login with incorrect password."""
        # Create a user first
        user_in = UserCreate(
            email=user_data["email"],
            password=user_data["password"],
            full_name=user_data["full_name"]
        )
        await crud.user.create(db, obj_in=user_in)
        await db.commit()
        
        # Test login with wrong password
        login_data = {
            "username": user_data["email"],
            "password": "wrongpassword",
        }
        response = await async_client.post(
            "/auth/login/access-token",
            data=login_data,
            headers={"Content-Type": "application/x-www-form-urlencoded"}
        )
        
        assert response.status_code == status.HTTP_400_BAD_REQUEST
        assert "Incorrect email or password" in response.json()["detail"]

    async def test_login_nonexistent_user(self, async_client: AsyncClient):
        """Test login with a non-existent user."""
        login_data = {
            "username": "nonexistent@example.com",
            "password": "password",
        }
        response = await async_client.post(
            "/auth/login/access-token",
            data=login_data,
            headers={"Content-Type": "application/x-www-form-urlencoded"}
        )
        
        assert response.status_code == status.HTTP_400_BAD_REQUEST
        assert "Incorrect email or password" in response.json()["detail"]

    async def test_get_current_user(self, async_client: AsyncClient, db: AsyncSession, user_data: dict):
        """Test retrieving the current authenticated user."""
        # Create a user
        user_in = UserCreate(
            email=user_data["email"],
            password=user_data["password"],
            full_name=user_data["full_name"]
        )
        user = await crud.user.create(db, obj_in=user_in)
        await db.commit()
        
        # Login to get token
        login_data = {
            "username": user_data["email"],
            "password": user_data["password"],
        }
        response = await async_client.post(
            "/auth/login/access-token",
            data=login_data,
            headers={"Content-Type": "application/x-www-form-urlencoded"}
        )
        
        token = response.json()["access_token"]
        
        # Get current user
        response = await async_client.get(
            "/api/v1/users/me/",
            headers={"Authorization": f"Bearer {token}"}
        )
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert data["email"] == user_data["email"]
        assert data["full_name"] == user_data["full_name"]
        assert "hashed_password" not in data

    async def test_get_current_user_unauthorized(self, async_client: AsyncClient):
        """Test retrieving current user without authentication."""
        response = await async_client.get("/api/v1/users/me/")
        assert response.status_code == status.HTTP_401_UNAUTHORIZED
        assert "Not authenticated" in response.json()["detail"]

    async def test_refresh_token(self, async_client: AsyncClient, db: AsyncSession, user_data: dict):
        """Test refreshing an access token with a refresh token."""
        # Create a user
        user_in = UserCreate(
            email=user_data["email"],
            password=user_data["password"],
            full_name=user_data["full_name"]
        )
        await crud.user.create(db, obj_in=user_in)
        await db.commit()
        
        # Login to get tokens
        login_data = {
            "username": user_data["email"],
            "password": user_data["password"],
        }
        response = await async_client.post(
            "/auth/login/access-token",
            data=login_data,
            headers={"Content-Type": "application/x-www-form-urlencoded"}
        )
        
        refresh_token = response.json()["refresh_token"]
        
        # Refresh the token
        response = await async_client.post(
            "/api/v1/auth/login/refresh-token/",
            json={"refresh_token": refresh_token}
        )
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert "access_token" in data
        assert "refresh_token" in data
        assert data["token_type"] == "bearer"
        
        # Verify the new access token works
        new_token = data["access_token"]
        response = await async_client.get(
            "/api/v1/users/me/",
            headers={"Authorization": f"Bearer {new_token}"}
        )
        assert response.status_code == status.HTTP_200_OK
