import sys
from pathlib import Path
import asyncio
import inspect

# Add the project root to the Python path
sys.path.append(str(Path(__file__).parent.parent))

print("=== Debugging Model Registration ===\n")

# Import the application's Base and models
from app.db.base_class import Base

print("=== Base Class Information ===")
print(f"Base class: {Base}")
print(f"Base metadata: {Base.metadata}")
print(f"Tables in metadata: {list(Base.metadata.tables.keys())}")

# Import all models
print("\n=== Importing Models ===")
from app.models.user import User
from app.models.project import Project, ProjectMember
from app.models.task import Task, Label, TaskLabel
from app.models.comment import Comment

# List all models
models = [User, Project, ProjectMember, Task, Label, TaskLabel, Comment]

print("\n=== Model Information ===")
for model in models:
    print(f"\n{model.__name__}:")
    print(f"  Module: {model.__module__}")
    print(f"  Table name: {getattr(model, '__tablename__', 'N/A')}")
    print(f"  Table object: {getattr(model, '__table__', 'N/A')}")
    if hasattr(model, '__table__'):
        print(f"  Table columns: {[c.name for c in model.__table__.columns]}")

# Check metadata after imports
print("\n=== Metadata After Imports ===")
print(f"Tables in metadata: {list(Base.metadata.tables.keys())}")

# Test database path
test_db_path = str(Path(__file__).parent.parent / "debug_models.db")
if Path(test_db_path).exists():
    Path(test_db_path).unlink()

test_db_url = f"sqlite:///{test_db_path}"

async def test_table_creation():
    from sqlalchemy import create_engine
    
    print("\n=== Testing Table Creation ===")
    engine = create_engine(test_db_url, echo=True)
    
    print("\nCreating tables...")
    Base.metadata.create_all(engine)
    
    print("\n=== Verifying Tables ===")
    with engine.connect() as conn:
        from sqlalchemy import text
        result = conn.execute(text("SELECT name FROM sqlite_master WHERE type='table';"))
        tables = [row[0] for row in result]
        print("\nTables in database:", tables)
        
        # Check for expected tables
        expected_tables = {'users', 'projects', 'project_members', 'tasks', 'labels', 'task_labels', 'comments'}
        missing_tables = expected_tables - set(tables)
        
        if missing_tables:
            print(f"\n❌ Missing tables: {missing_tables}")
            return False
        
        print("\n✅ All expected tables were created!")
        return True

if __name__ == "__main__":
    print("\n=== Starting Debug Session ===")
    
    # Run the async test
    success = asyncio.run(test_table_creation())
    
    if success:
        print("\n✅ Debug completed successfully!")
    else:
        print("\n❌ Debug found issues!")
        sys.exit(1)
