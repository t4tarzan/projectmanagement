import os
import sys
from pathlib import Path
from typing import AsyncGenerator, Generator

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient
from httpx import AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine
from sqlalchemy.orm import sessionmaker

# Add the project root to the Python path
sys.path.append(str(Path(__file__).parent.parent))

# Set test environment variables
os.environ["ENV_STATE"] = "test"
os.environ["DATABASE_URL"] = "sqlite+aiosqlite:///./test.db"
os.environ["SECRET_KEY"] = "test-secret-key"
os.environ["ALGORITHM"] = "HS256"
os.environ["ACCESS_TOKEN_EXPIRE_MINUTES"] = "30"
os.environ["FIRST_SUPERUSER_EMAIL"] = "admin@example.com"
os.environ["FIRST_SUPERUSER_PASSWORD"] = "testpassword"

# Import app components after setting environment variables
import sys
from pathlib import Path

# Add the project root to the Python path
sys.path.append(str(Path(__file__).parent.parent))

from app.core.config import settings
from app.db.base_class import Base
from app.db.session import get_async_db, async_session, get_db, engine, async_engine
from app.main import app

# Import all models to ensure they are registered with SQLAlchemy
# This must be done before creating the engine
from app.models import (
    User, Project, Task, Comment,  # noqa: F401
    ProjectMember, Label, TaskLabel  # noqa: F401
)

# Import all model modules to ensure they are registered with Base.metadata
from app.models import user, project, task, comment  # noqa: F401

# Import the Base class after models to ensure all models are registered
from app.db.base_class import Base  # noqa: F401

# Force SQLAlchemy to configure all mappers
from sqlalchemy.orm import configure_mappers

# Ensure all models are loaded and registered
configure_mappers()

# Print registered tables for debugging
print("Registered tables:", list(Base.metadata.tables.keys()))

# Make sure all models are imported and associated with Base.metadata
from app.models.user import User as _  # noqa: F401
from app.models.project import Project as _, ProjectMember as _  # noqa: F401
from app.models.task import Task as _, Label as _, TaskLabel as _  # noqa: F401
from app.models.comment import Comment as _  # noqa: F401

# Force configure mappers again after all models are imported
configure_mappers()

# Print final registered tables
print("Final registered tables:", list(Base.metadata.tables.keys()))

# Test database URL - using absolute path to avoid any path resolution issues
test_db_path = str(Path(__file__).parent.parent / "test.db")
TEST_DATABASE_URL = os.getenv("DATABASE_URL", f"sqlite+aiosqlite:///{test_db_path}")
print(f"Using test database at: {test_db_path}")

# Create a new async engine for testing
test_engine = create_async_engine(
    TEST_DATABASE_URL,
    echo=True,
    future=True,
    connect_args={"check_same_thread": False}
)

# Create a new async session factory for testing
TestingSessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=test_engine,
    class_=AsyncSession,
    expire_on_commit=False
)

@pytest.fixture(scope="session")
def event_loop():
    """Create an instance of the default event loop for each test case."""
    import asyncio
    loop = asyncio.get_event_loop_policy().new_event_loop()
    yield loop
    loop.close()

@pytest.fixture(scope="session")
async def init_test_db():
    """Initialize the test database with all tables."""
    # Import all models to ensure they are registered with SQLAlchemy
    from app.models.user import User  # noqa: F401
    from app.models.project import Project, ProjectMember  # noqa: F401
    from app.models.task import Task, Label, TaskLabel  # noqa: F401
    from app.models.comment import Comment  # noqa: F401
    
    # Force SQLAlchemy to configure all mappers
    from sqlalchemy.orm import configure_mappers
    configure_mappers()
    
    # Print registered tables for debugging
    print("\n=== Registered Tables ===")
    for table_name, table in Base.metadata.tables.items():
        print(f"Table: {table_name}")
        for column in table.columns:
            print(f"  Column: {column.name} ({column.type})")
    
    # Create a synchronous engine for table creation
    from sqlalchemy import create_engine
    sync_engine = create_engine("sqlite:///test.db")
    
    # Drop all tables first to ensure a clean state
    print("\n=== Dropping existing tables ===")
    Base.metadata.drop_all(sync_engine)
    
    # Create all tables
    print("\n=== Creating tables ===")
    Base.metadata.create_all(sync_engine)
    
    # Verify tables were created
    print("\n=== Verifying tables were created ===")
    from sqlalchemy import inspect
    inspector = inspect(sync_engine)
    tables = inspector.get_table_names()
    print("Tables in database:", tables)
    
    # Verify each expected table exists
    expected_tables = {'users', 'projects', 'project_members', 'tasks', 'labels', 'task_labels', 'comments'}
    missing_tables = expected_tables - set(tables)
    if missing_tables:
        print(f"WARNING: Missing tables: {missing_tables}")
    else:
        print("✅ All expected tables were created!")
    
    # Import the database initialization function
    from app.db.init_db import create_initial_admin
    
    # Create an async session to use for the admin user creation
    async with TestingSessionLocal() as session:
        try:
            # Create the initial admin user
            await create_initial_admin()
            await session.commit()
            print("✅ Admin user created successfully")
        except Exception as e:
            await session.rollback()
            print(f"Error creating admin user: {e}")
    
    # Yield control back to the test
    yield
    
    # Clean up after tests
    print("\n=== Cleaning up test database ===")
    Base.metadata.drop_all(sync_engine)

# Override the get_db dependency to use the test database
@pytest.fixture(scope="function")
async def db(init_test_db):
    async with TestingSessionLocal() as session:
        yield session
        await session.rollback()

# Create a test client that uses the test database
@pytest.fixture(scope="function")
async def async_client(db):
    # Override the database dependency
    async def override_get_db():
        try:
            yield db
        finally:
            await db.close()
    
    app.dependency_overrides[get_db] = override_get_db
    app.dependency_overrides[get_async_db] = override_get_db
    
    # Configure test client to follow redirects and use HTTPS
    async with AsyncClient(
        app=app,
        base_url="https://test/api/v1",
        follow_redirects=True,
        headers={"Host": "test"}
    ) as client:
        yield client
    
    # Clean up overrides
    app.dependency_overrides.clear()

# For backward compatibility
@pytest.fixture(scope="function")
async def client(async_client: AsyncClient) -> AsyncGenerator[AsyncClient, None]:
    """Alias for async_client for backward compatibility."""
    return async_client

# Test data fixtures
@pytest.fixture
def user_data():
    """Test user data with a unique email for each test."""
    import uuid
    return {
        "email": f"test-{uuid.uuid4().hex[:8]}@example.com",
        "password": "testpassword123",
        "full_name": "Test User",
    }

@pytest.fixture
def project_data():
    """Test project data."""
    return {
        "name": "Test Project",
        "description": "A test project",
    }

@pytest.fixture
def task_data():
    """Test task data."""
    return {
        "title": "Test Task",
        "description": "A test task",
        "status": "todo",
        "priority": "medium"
    }

@pytest.fixture
def comment_data():
    """Test comment data."""
    return {
        "content": "This is a test comment"
    }

@pytest.fixture
def label_data():
    """Test label data."""
    return {
        "name": "Test Label",
        "color": "#FF0000"
    }
