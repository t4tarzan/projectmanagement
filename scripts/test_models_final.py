import sys
from pathlib import Path
import os

# Add the project root to the Python path
sys.path.append(str(Path(__file__).parent.parent))

# Set up test database
TEST_DB = str(Path(__file__).parent.parent / "final_test.db")
if os.path.exists(TEST_DB):
    os.unlink(TEST_DB)

# Set environment variable for test database
os.environ["SQLALCHEMY_DATABASE_URI"] = f"sqlite:///{TEST_DB}"

print("=== Testing Model Registration (Final) ===\n")

# 1. First, import Base to ensure it's initialized
print("1. Importing Base...")
from app.db.base_class import Base, metadata

# 2. Then import SQLAlchemy
from sqlalchemy import create_engine, inspect
from sqlalchemy.orm import sessionmaker

# 3. Create engine
engine = create_engine(os.environ["SQLALCHEMY_DATABASE_URI"], echo=True)

# 4. Import models (this should trigger model registration)
print("\n2. Importing models...")
from app.models import User, Project, ProjectMember, Task, Label, TaskLabel, Comment

# 5. Verify metadata
print("\n3. Verifying metadata...")
print(f"Number of tables in metadata: {len(metadata.tables)}")
print("Tables in metadata:", list(metadata.tables.keys()))

# 6. Create all tables
print("\n4. Creating tables...")
Base.metadata.create_all(engine)

# 7. Verify tables were created
print("\n5. Verifying database tables...")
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
    SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    db = SessionLocal()
    
    try:
        # Create a test user
        user = User(
            email="test@example.com",
            hashed_password="hashed_password",
            full_name="Test User",
            is_active=True,
            is_superuser=False
        )
        db.add(user)
        db.commit()
        db.refresh(user)
        print("✅ Created test user")
        
        # Create a test project
        project = Project(
            name="Test Project",
            description="A test project",
            owner_id=user.id,
            is_active=True
        )
        db.add(project)
        db.commit()
        db.refresh(project)
        print("✅ Created test project")
        
        # Verify data was created
        user_count = db.query(User).count()
        project_count = db.query(Project).count()
        print(f"✅ Database contains {user_count} users and {project_count} projects")
        
    except Exception as e:
        print(f"❌ Error during data operations: {e}")
        db.rollback()
        raise
    finally:
        db.close()
