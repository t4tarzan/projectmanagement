import sys
from pathlib import Path

# Add the project root to the Python path
sys.path.append(str(Path(__file__).parent.parent))

from sqlalchemy import create_engine, inspect
from sqlalchemy.orm import sessionmaker

# Import the Base class and all models
from app.db.base_class import Base
from app.models.user import User
from app.models.project import Project, ProjectMember
from app.models.task import Task, Label, TaskLabel
from app.models.comment import Comment

def inspect_models():
    # Create an in-memory SQLite database for inspection
    engine = create_engine('sqlite:///:memory:', echo=True)
    
    print("\n=== Inspecting SQLAlchemy Metadata ===")
    print(f"Metadata: {Base.metadata}")
    
    # List all tables in the metadata
    print("\n=== Tables in metadata ===")
    for table in Base.metadata.tables.values():
        print(f"Table: {table.name}")
        print(f"  Columns: {[c.name for c in table.columns]}")
        print(f"  Primary key: {[c.name for c in table.primary_key]}")
    
    # Create all tables
    print("\n=== Creating tables in memory ===")
    Base.metadata.create_all(bind=engine)
    
    # Inspect the database
    inspector = inspect(engine)
    print("\n=== Tables in database ===")
    print(inspector.get_table_names())
    
    # Check if all expected tables exist
    expected_tables = {'users', 'projects', 'project_members', 'tasks', 'labels', 'task_labels', 'comments'}
    tables_in_db = set(inspector.get_table_names())
    
    print("\n=== Missing tables ===")
    missing_tables = expected_tables - tables_in_db
    for table in missing_tables:
        print(f"- {table}")
    
    if not missing_tables:
        print("All expected tables were created successfully!")
    else:
        print(f"\nMissing {len(missing_tables)} tables")

if __name__ == "__main__":
    print("Inspecting SQLAlchemy models...")
    inspect_models()
