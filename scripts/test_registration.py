import sys
from pathlib import Path

# Add the project root to the Python path
sys.path.append(str(Path(__file__).parent.parent))

from sqlalchemy import create_engine, text, MetaData, Table, Column, Integer, String, ForeignKey
from sqlalchemy.orm import sessionmaker, relationship, declarative_base

print("=== Testing SQLAlchemy Model Registration ===\n")

# Create a fresh metadata and base class
metadata = MetaData()
Base = declarative_base(metadata=metadata)

# Import all models and patch their base classes
from app.models.user import User
from app.models.project import Project, ProjectMember
from app.models.task import Task, Label, TaskLabel
from app.models.comment import Comment

# Force model registration by setting __abstract__ = False
for model in [User, Project, ProjectMember, Task, Label, TaskLabel, Comment]:
    model.metadata = metadata
    if hasattr(model, '__table__'):
        print(f"Registered table: {model.__tablename__}")
        print(f"  Columns: {[c.name for c in model.__table__.columns]}")
    else:
        print(f"Warning: {model.__name__} has no table!")

# Create an in-memory SQLite database
engine = create_engine('sqlite:///:memory:', echo=True)
print("\n=== Creating tables in memory ===")
metadata.create_all(engine)

# Verify tables were created
from sqlalchemy import inspect
inspector = inspect(engine)
tables = inspector.get_table_names()
print("\n=== Tables in database ===")
for table in tables:
    print(f"- {table}")
    print(f"  Columns: {inspector.get_columns(table)}")

# Check if all expected tables exist
expected_tables = {'users', 'projects', 'project_members', 'tasks', 'labels', 'task_labels', 'comments'}
missing_tables = expected_tables - set(tables)

if missing_tables:
    print("\n❌ Missing tables:")
    for table in missing_tables:
        print(f"- {table}")
else:
    print("\n✅ All tables created successfully!")
