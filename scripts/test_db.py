import asyncio
import os
import sys
from pathlib import Path

# Add the project root to the Python path
sys.path.append(str(Path(__file__).parent.parent))

from sqlalchemy import text
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker

# Import the Base class first
from app.db.base_class import Base

# Import all model modules to ensure they are registered with Base.metadata
from app.models import user, project, task, comment  # noqa: F401

# Explicitly import all model classes to ensure they are registered with SQLAlchemy
from app.models.user import User  # noqa: F401
from app.models.project import Project, ProjectMember  # noqa: F401
from app.models.task import Task, Label, TaskLabel  # noqa: F401
from app.models.comment import Comment  # noqa: F401

# Force SQLAlchemy to configure all mappers and set up table metadata
from sqlalchemy.orm import configure_mappers

# Configure mappers to set up the metadata
configure_mappers()

# Verify that tables are registered
print("Registered tables in metadata:", list(Base.metadata.tables.keys()))

# Test database URL
test_db_path = str(Path(__file__).parent.parent / "test_manual.db")
TEST_DATABASE_URL = f"sqlite+aiosqlite:///{test_db_path}"

async def test_database():
    # Remove existing test database if it exists
    if os.path.exists(test_db_path):
        os.remove(test_db_path)
    
    # Create a new async engine for testing
    engine = create_async_engine(
        TEST_DATABASE_URL,
        echo=True,
        future=True,
        connect_args={"check_same_thread": False}
    )
    
    # Create all tables
    print("\n=== Creating tables ===")
    print("Tables to be created:", list(Base.metadata.tables.keys()))
    
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)
        await conn.run_sync(Base.metadata.create_all)
    
    # Verify tables were created
    print("\n=== Verifying tables ===")
    async with engine.connect() as conn:
        result = await conn.execute(text("SELECT name FROM sqlite_master WHERE type='table';"))
        tables = [row[0] for row in result]
        print("Tables in database:", tables)
        
        # Check if all expected tables exist
        expected_tables = {'users', 'projects', 'project_members', 'tasks', 'labels', 'task_labels', 'comments'}
        missing_tables = expected_tables - set(tables)
        if missing_tables:
            print(f"WARNING: Missing tables: {missing_tables}")
        else:
            print("All expected tables were created successfully!")
    
    # Test database operations
    print("\n=== Testing database operations ===")
    async_session_maker = sessionmaker(
        bind=engine,
        class_=AsyncSession,
        expire_on_commit=False,
        autocommit=False,
        autoflush=False,
    )
    
    async with async_session_maker() as session:
        # Test inserting a user
        from app.core.security import get_password_hash
        
        # Create user with proper attributes (matching the User model)
        user = User(
            email="test@example.com",
            hashed_password=get_password_hash("testpassword"),
            full_name="Test User",
            is_active=True,
            is_superuser=False
        )
        
        session.add(user)
        await session.commit()
        await session.refresh(user)
        print(f"Created user: {user.email} with ID: {user.id}")
        
        # Verify user was inserted
        result = await session.execute(text("SELECT id, email, full_name, is_active, is_superuser FROM users;"))
        users = [dict(row) for row in result.mappings()]
        print(f"Users in database: {users}")
    
    print("\n=== Test completed successfully! ===")

if __name__ == "__main__":
    asyncio.run(test_database())
