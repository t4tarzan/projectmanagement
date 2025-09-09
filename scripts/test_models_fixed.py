import sys
from pathlib import Path
import os

# Add the project root to the Python path
sys.path.append(str(Path(__file__).parent.parent))

# Set up test database
TEST_DB = str(Path(__file__).parent.parent / "models_fixed_test.db")
if os.path.exists(TEST_DB):
    os.unlink(TEST_DB)

# Set environment variable for test database
os.environ["SQLALCHEMY_DATABASE_URI"] = f"sqlite:///{TEST_DB}"

print("=== Testing Model Registration and Table Creation ===\n")

# Import SQLAlchemy
from sqlalchemy import create_engine, text, inspect
from sqlalchemy.orm import sessionmaker

print("1. Importing Base and models...")
# Import Base first
from app.db.base_class import Base, metadata

# Then import all models
from app.models.user import User
from app.models.project import Project, ProjectMember
from app.models.task import Task, Label, TaskLabel
from app.models.comment import Comment

print("2. Creating engine and session...")
# Create engine and session
engine = create_engine(os.environ["SQLALCHEMY_DATABASE_URI"], echo=True)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

print("\n3. Verifying model registration...")
print(f"Number of tables in metadata: {len(metadata.tables)}")
print("Tables in metadata:", list(metadata.tables.keys()))

print("\n4. Creating tables...")
# Create all tables
Base.metadata.create_all(engine)

print("\n5. Verifying database tables...")
# Verify tables were created
inspector = inspect(engine)
tables = inspector.get_table_names()
print("Tables in database:", tables)

# Check for expected tables
expected_tables = {'users', 'projects', 'project_members', 'tasks', 'labels', 'task_labels', 'comments'}
missing_tables = expected_tables - set(tables)

if missing_tables:
    print(f"\n❌ Missing tables: {missing_tables}")
    
    # Debug: Check each model's metadata
    print("\n=== Model Debug Info ===")
    for model in [User, Project, ProjectMember, Task, Label, TaskLabel, Comment]:
        print(f"\n{model.__name__}:")
        print(f"  Module: {model.__module__}")
        print(f"  Table name: {getattr(model, '__tablename__', 'N/A')}")
        print(f"  Table object: {getattr(model, '__table__', 'N/A')}")
        if hasattr(model, '__table__'):
            print(f"  Table columns: {[c.name for c in model.__table__.columns]}")
else:
    print("\n✅ All expected tables were created!")
    
    # Test basic operations
    print("\n=== Testing Basic Operations ===")
    db = SessionLocal()
    
    try:
        # Create a test user
        user = User(
            email="test@example.com",
            hashed_password="hashed_password",
            full_name="Test User"
        )
        db.add(user)
        db.commit()
        db.refresh(user)
        print("✅ Created test user")
        
        # Verify user was created
        user_count = db.query(User).count()
        print(f"✅ Database contains {user_count} users")
        
    except Exception as e:
        print(f"❌ Error during data operations: {e}")
        db.rollback()
    finally:
        db.close()
