# Import the Base class first to ensure it's initialized
from app.db.base_class import Base, metadata

# Import all models in the correct order to avoid circular imports
# The order matters because of relationships between models
from .user import User  # noqa: F401
from .project import Project, ProjectMember  # noqa: F401
from .task import Task, Label, TaskLabel  # noqa: F401
from .comment import Comment  # noqa: F401

# This makes all models available when importing from app.models
__all__ = [
    'User',
    'Project',
    'ProjectMember',
    'Task',
    'Label',
    'TaskLabel',
    'Comment'
]

# Configure mappers after all models are imported
from sqlalchemy.orm import configure_mappers
configure_mappers()

# For debugging
print("\n=== Models Initialized ===")
print("The following models have been registered:")
for model in __all__:
    print(f"- {model}")

# Print table information
print("\n=== Registered Tables ===")
for table_name, table in Base.metadata.tables.items():
    print(f"Table: {table_name}")
    for column in table.columns:
        print(f"  Column: {column.name} ({column.type}" +
              (" [PK]" if column.primary_key else "") +
              (" [FK]" if column.foreign_keys else "") + ")")

# Verify all expected tables are registered
expected_tables = {'users', 'projects', 'project_members', 'tasks', 'labels', 'task_labels', 'comments'}
registered_tables = set(Base.metadata.tables.keys())
missing_tables = expected_tables - registered_tables

if missing_tables:
    print(f"\n❌ Missing tables: {missing_tables}")
else:
    print("\n✅ All expected tables are registered!")
