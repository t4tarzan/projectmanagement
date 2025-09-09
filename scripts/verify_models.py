import sys
from pathlib import Path

# Add the project root to the Python path
sys.path.append(str(Path(__file__).parent.parent))

from sqlalchemy import create_engine, inspect

# Import all model modules to ensure they are registered with Base.metadata
from app.models import user, project, task, comment  # noqa: F401

# Explicitly import all model classes
from app.models.user import User  # noqa: F401
from app.models.project import Project, ProjectMember  # noqa: F401
from app.models.task import Task, Label, TaskLabel  # noqa: F401
from app.models.comment import Comment  # noqa: F401

# Import Base after models to ensure all models are registered
from app.db.base_class import Base

# Print all registered tables
print("\n=== Registered tables in metadata ===")
print("Tables:", list(Base.metadata.tables.keys()))
print("\nTable details:")
for table_name, table in Base.metadata.tables.items():
    print(f"\nTable: {table_name}")
    print("Columns:", [c.name for c in table.columns])
    print("Primary key:", [c.name for c in table.primary_key])
    print("Foreign keys:", [f"{fk.column.table.name}.{fk.column.name}" for fk in table.foreign_keys])

# Create an in-memory SQLite database to test table creation
print("\n=== Testing table creation in memory ===")
engine = create_engine("sqlite:///:memory:", echo=True)

# Create all tables
print("\nCreating tables...")
Base.metadata.create_all(bind=engine)

# Verify tables were created
print("\n=== Verifying tables in database ===")
inspector = inspect(engine)
tables = inspector.get_table_names()
print("Tables in database:", tables)

# Check if all expected tables exist
expected_tables = {'users', 'projects', 'project_members', 'tasks', 'labels', 'task_labels', 'comments'}
missing_tables = expected_tables - set(tables)
if missing_tables:
    print(f"\nWARNING: Missing tables: {missing_tables}")
    print("\nPossible causes:")
    print("1. Models are not properly imported")
    print("2. Models are not inheriting from Base")
    print("3. Models are not being discovered by SQLAlchemy")
    
    # Check if models have __tablename__
    print("\nChecking model attributes:")
    for model in [User, Project, ProjectMember, Task, Label, TaskLabel, Comment]:
        print(f"\n{model.__name__}:")
        print(f"  __tablename__: {getattr(model, '__tablename__', 'NOT FOUND')}")
        print(f"  __table__: {'FOUND' if hasattr(model, '__table__') else 'NOT FOUND'}")
        if hasattr(model, '__table__'):
            print(f"  Table name: {model.__table__.name}")
            print(f"  Columns: {[c.name for c in model.__table__.columns]}")
else:
    print("\nAll expected tables were created successfully!")
