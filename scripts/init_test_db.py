import os
import sys
from pathlib import Path

# Add the project root to the Python path
sys.path.append(str(Path(__file__).parent.parent))

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

# Import the Base class first
from app.db.base_class import Base

# Explicitly import all model classes to ensure they are registered with SQLAlchemy
from app.models.user import User  # noqa: F401
from app.models.project import Project, ProjectMember  # noqa: F401
from app.models.task import Task, Label, TaskLabel  # noqa: F401
from app.models.comment import Comment  # noqa: F401

# Configure mappers after all models are imported
from sqlalchemy.orm import configure_mappers
configure_mappers()

# Test database path
test_db_path = str(Path(__file__).parent.parent / "test.db")
TEST_DATABASE_URL = f"sqlite:///{test_db_path}"

def init_test_database():
    # Remove existing test database if it exists
    if os.path.exists(test_db_path):
        os.remove(test_db_path)
    
    # Create a new engine for testing (synchronous for table creation)
    engine = create_engine(
        TEST_DATABASE_URL,
        echo=True,
        future=True
    )
    
    print("\n=== Creating all tables ===")
    # Create all tables
    Base.metadata.create_all(bind=engine)
    
    # Verify tables were created
    print("\n=== Verifying tables ===")
    SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    
    with SessionLocal() as session:
        # Check if tables exist
        from sqlalchemy import text
        result = session.execute(text("SELECT name FROM sqlite_master WHERE type='table';"))
        tables = [row[0] for row in result]
        print("\nTables in database:")
        for table in tables:
            print(f"- {table}")
        
        # Check if all expected tables exist
        expected_tables = {'users', 'projects', 'project_members', 'tasks', 'labels', 'task_labels', 'comments'}
        missing_tables = expected_tables - set(tables)
        
        if missing_tables:
            print(f"\nERROR: Missing tables: {missing_tables}")
            return False
        else:
            print("\nAll tables created successfully!")
            return True

if __name__ == "__main__":
    print("Initializing test database...")
    success = init_test_database()
    if success:
        print("\nTest database initialized successfully!")
        print(f"Database path: {test_db_path}")
    else:
        print("\nFailed to initialize test database.")
        sys.exit(1)
