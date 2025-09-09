import os
import sys
from pathlib import Path

# Add the project root to the Python path
sys.path.append(str(Path(__file__).parent.parent))

from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker

# Import the Base class and all models
from app.db.base_class import Base
from app.models.user import User  # noqa: F401
from app.models.project import Project, ProjectMember  # noqa: F401
from app.models.task import Task, Label, TaskLabel  # noqa: F401
from app.models.comment import Comment  # noqa: F401

# Test database path
test_db_path = str(Path(__file__).parent.parent / "test_actual.db")
TEST_DATABASE_URL = f"sqlite:///{test_db_path}"

def test_database():
    # Remove existing test database if it exists
    if os.path.exists(test_db_path):
        os.remove(test_db_path)
    
    print(f"\n=== Creating test database at {test_db_path} ===")
    
    # Create engine and session
    engine = create_engine(TEST_DATABASE_URL, echo=True)
    SessionLocal = sessionmaker(bind=engine)
    
    # Import models after creating engine to ensure proper registration
    from app.models.user import User
    from app.models.project import Project, ProjectMember
    from app.models.task import Task, Label, TaskLabel
    from app.models.comment import Comment
    
    print("\n=== Creating all tables ===")
    # Create all tables
    Base.metadata.create_all(bind=engine)
    
    # Verify tables were created
    print("\n=== Verifying tables ===")
    with SessionLocal() as session:
        # Check if tables exist
        result = session.execute(text("SELECT name FROM sqlite_master WHERE type='table';"))
        tables = [row[0] for row in result]
        
        print("\nTables in database:")
        for table in tables:
            print(f"- {table}")
        
        # Check if all expected tables exist
        expected_tables = {'users', 'projects', 'project_members', 'tasks', 'labels', 'task_labels', 'comments'}
        missing_tables = expected_tables - set(tables)
        
        if missing_tables:
            print(f"\n❌ Missing tables: {missing_tables}")
            return False
        
        print("\n✅ All tables created successfully!")
        return True

if __name__ == "__main__":
    print("Testing database connection and table creation...")
    success = test_database()
    
    if success:
        print("\n✅ Database test completed successfully!")
    else:
        print("\n❌ Database test failed!")
        sys.exit(1)
