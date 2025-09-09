#!/usr/bin/env python3
"""
Check if models are properly registered with SQLAlchemy's metadata.
"""
import sys
from pathlib import Path

# Add project root to path
sys.path.append(str(Path(__file__).parent.parent))

print("=== Checking Model Registration ===\n")

# Import Base and models
from app.db.base_class import Base, metadata

# Print metadata information
print("=== Metadata Information ===")
print(f"Metadata: {metadata}")
print(f"Number of tables in metadata: {len(metadata.tables)}")
print("Tables in metadata:", list(metadata.tables.keys()))

# Try to import all models
print("\n=== Importing Models ===")
try:
    from app.models.user import User
    print("✅ User model imported")
    from app.models.project import Project, ProjectMember
    print("✅ Project and ProjectMember models imported")
    from app.models.task import Task, Label, TaskLabel
    print("✅ Task, Label, and TaskLabel models imported")
    from app.models.comment import Comment
    print("✅ Comment model imported")
    
    # Configure mappers
    from sqlalchemy.orm import configure_mappers
    print("\n=== Configuring Mappers ===")
    configure_mappers()
    
    # Print metadata information after imports
    print("\n=== Metadata After Imports ===")
    print(f"Number of tables in metadata: {len(metadata.tables)}")
    print("Tables in metadata:", list(metadata.tables.keys()))
    
    # Check if models have __table__ attribute
    print("\n=== Model Table Attributes ===")
    models = [User, Project, ProjectMember, Task, Label, TaskLabel, Comment]
    for model in models:
        table_attr = getattr(model, "__table__", None)
        has_table = table_attr is not None
        print(f"{model.__name__}: {'✅' if has_table else '❌'} Table: {table_attr}")
    
    print("\n=== Model Registration Check Complete ===")
    
except Exception as e:
    print(f"❌ Error: {str(e)}")
    raise
