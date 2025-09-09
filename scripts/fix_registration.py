import sys
from pathlib import Path

# Add the project root to the Python path
sys.path.append(str(Path(__file__).parent.parent))

from sqlalchemy import create_engine, MetaData, Table, Column, Integer, String, ForeignKey, text
from sqlalchemy.orm import declarative_base, sessionmaker

print("=== Fixing Model Registration ===\n")

# Create a fresh metadata object
metadata = MetaData()

# Create a new base class with the fresh metadata
Base = declarative_base(metadata=metadata)

# Import all models
print("Importing models...")
from app.models.user import User
from app.models.project import Project, ProjectMember
from app.models.task import Task, Label, TaskLabel
from app.models.comment import Comment

# Print model information
print("\n=== Model Information ===")
for model in [User, Project, ProjectMember, Task, Label, TaskLabel, Comment]:
    print(f"\n{model.__name__}:")
    print(f"  Table name: {getattr(model, '__tablename__', 'N/A')}")
    print(f"  Table object: {getattr(model, '__table__', 'N/A')}")
    if hasattr(model, '__table__'):
        print(f"  Table columns: {[c.name for c in model.__table__.columns]}")

# Configure mappers
print("\nConfiguring mappers...")
from sqlalchemy.orm import configure_mappers
configure_mappers()

# Print metadata information
print("\n=== Metadata Information ===")
print(f"Tables in metadata: {list(metadata.tables.keys())}")

# Test database path
test_db_path = str(Path(__file__).parent.parent / "fixed_models.db")
if Path(test_db_path).exists():
    Path(test_db_path).unlink()

test_db_url = f"sqlite:///{test_db_path}"

# Create tables
print(f"\nCreating database at {test_db_path}...")
engine = create_engine(test_db_url, echo=True)
Base.metadata.create_all(engine)

# Verify tables were created
print("\n=== Verifying Tables ===")
with engine.connect() as conn:
    result = conn.execute(text("SELECT name FROM sqlite_master WHERE type='table';"))
    tables = [row[0] for row in result]
    print("\nTables in database:", tables)
    
    # Check for expected tables
    expected_tables = {'users', 'projects', 'project_members', 'tasks', 'labels', 'task_labels', 'comments'}
    missing_tables = expected_tables - set(tables)
    
    if missing_tables:
        print(f"\n❌ Missing tables: {missing_tables}")
    else:
        print("\n✅ All expected tables were created!")
    
    # Check table structures
    print("\n=== Table Structures ===")
    for table_name in tables:
        print(f"\nTable: {table_name}")
        result = conn.execute(text(f"PRAGMA table_info({table_name});"))
        for row in result:
            print(f"  Column: {row[1]} ({row[2]})")

print("\n=== Test completed ===")
