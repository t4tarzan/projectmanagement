import os
import sys
from pathlib import Path
from sqlalchemy import create_engine, text, inspect
from sqlalchemy.orm import sessionmaker

# Add project root to path
sys.path.append(str(Path(__file__).parent.parent))

# Setup test database
TEST_DB = str(Path(__file__).parent.parent / "app_models_test.db")
if os.path.exists(TEST_DB):
    os.unlink(TEST_DB)

# Set environment variable for test database
os.environ["SQLALCHEMY_DATABASE_URI"] = f"sqlite:///{TEST_DB}"

print("=== Testing Application Models ===\n")

# 1. Import the application's Base and metadata
print("1. Importing Base and metadata...")
from app.db.base_class import Base, metadata

# 2. Import models
print("2. Importing models...")
from app.models.user import User
from app.models.project import Project, ProjectMember
from app.models.task import Task, Label, TaskLabel
from app.models.comment import Comment

# 3. Create engine
print("3. Creating engine...")
engine = create_engine(os.environ["SQLALCHEMY_DATABASE_URI"], echo=True)

# 4. Verify metadata before table creation
print("\n4. Verifying metadata...")
print(f"Number of tables in metadata: {len(metadata.tables)}")
print("Tables in metadata:", list(metadata.tables.keys()))

# 5. Create all tables
print("\n5. Creating tables...")
Base.metadata.create_all(engine)

# 6. Verify tables were created
print("\n6. Verifying database tables...")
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
