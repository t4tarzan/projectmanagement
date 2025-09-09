import sys
from pathlib import Path

# Add the project root to the Python path
sys.path.append(str(Path(__file__).parent.parent))

from sqlalchemy import create_engine, MetaData, Table, Column, Integer, String, ForeignKey, text
from sqlalchemy.orm import declarative_base, sessionmaker

print("=== Debugging SQLAlchemy Model Registration ===\n")

# Create a fresh metadata and base class
metadata = MetaData()
Base = declarative_base(metadata=metadata)

# Define a simple model to test
class TestModel(Base):
    __tablename__ = 'test_table'
    id = Column(Integer, primary_key=True)
    name = Column(String(50))

# Create an in-memory SQLite database
engine = create_engine('sqlite:///:memory:', echo=True)
print("\n=== Creating tables in memory ===")
Base.metadata.create_all(engine)

# Verify tables were created
with engine.connect() as conn:
    result = conn.execute(text("SELECT name FROM sqlite_master WHERE type='table';"))
    tables = [row[0] for row in result]
    print("\nTables in database:", tables)

# Now try with the actual models
print("\n=== Testing with actual models ===")

# Recreate metadata and base
metadata = MetaData()
Base = declarative_base(metadata=metadata)

# Import models after creating base
print("\n=== Importing models ===")
from app.models.user import User
from app.models.project import Project, ProjectMember
from app.models.task import Task, Label, TaskLabel
from app.models.comment import Comment

# Print model information
print("\n=== Model Information ===")
for model in [User, Project, ProjectMember, Task, Label, TaskLabel, Comment]:
    print(f"\nModel: {model.__name__}")
    print(f"  Table name: {getattr(model, '__tablename__', 'None')}")
    print(f"  Table object: {getattr(model, '__table__', 'None')}")
    if hasattr(model, '__table__'):
        print(f"  Table columns: {[c.name for c in model.__table__.columns]}")

# Print metadata information
print("\n=== Metadata Information ===")
print(f"Tables in metadata: {Base.metadata.tables.keys()}")

# Create a new engine with a file-based database
test_db_path = str(Path(__file__).parent.parent / "debug_models.db")
engine = create_engine(f'sqlite:///{test_db_path}', echo=True)

print("\n=== Creating tables with actual models ===")
Base.metadata.create_all(engine)

# Verify tables were created
with engine.connect() as conn:
    result = conn.execute(text("SELECT name FROM sqlite_master WHERE type='table';"))
    tables = [row[0] for row in result]
    print("\nTables in database:", tables)
    
    # Print the SQL that would be executed
    print("\n=== SQL Statements ===")
    from sqlalchemy.schema import CreateTable
    for table in Base.metadata.sorted_tables:
        print(f"\n{str(CreateTable(table).compile(engine))}")
