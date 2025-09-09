import os
import sys
from pathlib import Path
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker

# Add project root to path
sys.path.append(str(Path(__file__).parent.parent))

# Setup test database
TEST_DB = str(Path(__file__).parent.parent / "main_models_test.db")
if os.path.exists(TEST_DB):
    os.unlink(TEST_DB)

# Set environment variable for test database
os.environ["SQLALCHEMY_DATABASE_URI"] = f"sqlite:///{TEST_DB}"

print("=== Testing Main Application Models ===\n")

# Import the models module to trigger model registration
print("1. Importing models...")
from app.models import Base, metadata, User, Project, ProjectMember, Task, Label, TaskLabel, Comment

# Create engine
print("\n2. Creating engine...")
engine = create_engine(os.environ["SQLALCHEMY_DATABASE_URI"], echo=True)

# Verify metadata before table creation
print("\n3. Verifying metadata...")
print(f"Number of tables in metadata: {len(metadata.tables)}")
print("Tables in metadata:", list(metadata.tables.keys()))

# Create all tables
print("\n4. Creating tables...")
Base.metadata.create_all(engine)

# Verify tables were created
print("\n5. Verifying database tables...")
with engine.connect() as conn:
    result = conn.execute(text("SELECT name FROM sqlite_master WHERE type='table';"))
    tables = [row[0] for row in result]
    print("Tables in database:", tables)
    
    # Check for expected tables
    expected_tables = {'users', 'projects', 'project_members', 'tasks', 'labels', 'task_labels', 'comments'}
    missing_tables = expected_tables - set(tables)
    
    if missing_tables:
        print(f"\n❌ Missing tables: {missing_tables}")
    else:
        print("\n✅ All expected tables were created!")
        
        # Test inserting data
        print("\n=== Testing Data Insertion ===")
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
