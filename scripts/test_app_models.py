import sys
from pathlib import Path
import os

# Add the project root to the Python path
sys.path.append(str(Path(__file__).parent.parent))

from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker

# Import the application's Base and models
from app.db.base_class import Base
from app.models.user import User
from app.models.project import Project, ProjectMember
from app.models.task import Task, Label, TaskLabel
from app.models.comment import Comment

# Create a file-based SQLite database
test_db_path = str(Path(__file__).parent.parent / "test_app_models.db")
if os.path.exists(test_db_path):
    os.remove(test_db_path)

database_url = f"sqlite:///{test_db_path}"
engine = create_engine(database_url, echo=True)

# Create all tables
print("=== Creating tables for all models ===")
Base.metadata.create_all(engine)

# Verify tables were created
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
        try:
            result = conn.execute(text(f"PRAGMA table_info({table_name});"))
            for row in result:
                print(f"  Column: {row[1]} ({row[2]})")
        except Exception as e:
            print(f"  Error: {e}")

print("\n=== Test completed ===")
