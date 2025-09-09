import sys
from pathlib import Path

# Add the project root to the Python path
sys.path.append(str(Path(__file__).parent.parent))

from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker

# Import the original Base class and all models
from app.db.base_class import Base
from app.models.user import User  # noqa: F401
from app.models.project import Project, ProjectMember  # noqa: F401
from app.models.task import Task, Label, TaskLabel  # noqa: F401
from app.models.comment import Comment  # noqa: F401

# Create a file-based SQLite database
test_db_path = str(Path(__file__).parent.parent / "fixed_models.db")
TEST_DATABASE_URL = f"sqlite:///{test_db_path}"

def fix_models():
    # Remove existing test database if it exists
    if Path(test_db_path).exists():
        Path(test_db_path).unlink()
    
    print(f"\n=== Creating test database at {test_db_path} ===")
    
    # Create engine and session
    engine = create_engine(TEST_DATABASE_URL, echo=True)
    
    # Print metadata information before creating tables
    print("\n=== Metadata before table creation ===")
    print(f"Tables in metadata: {list(Base.metadata.tables.keys())}")
    
    # Create all tables
    print("\n=== Creating tables ===")
    Base.metadata.create_all(bind=engine)
    
    # Verify tables were created
    print("\n=== Verifying tables ===")
    with engine.connect() as conn:
        # Check if tables exist
        result = conn.execute(text("SELECT name FROM sqlite_master WHERE type='table';"))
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
    print("Fixing model registration and creating database tables...")
    success = fix_models()
    
    if success:
        print("\n✅ Database tables created successfully!")
    else:
        print("\n❌ Failed to create database tables!")
        sys.exit(1)
