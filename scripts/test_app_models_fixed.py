import sys
from pathlib import Path
import os

# Add the project root to the Python path
sys.path.append(str(Path(__file__).parent.parent))

# Set up test database
TEST_DB = str(Path(__file__).parent.parent / "app_test.db")
if os.path.exists(TEST_DB):
    os.unlink(TEST_DB)

# Set environment variable for test database
os.environ["SQLALCHEMY_DATABASE_URI"] = f"sqlite:///{TEST_DB}"

# Now import SQLAlchemy and create models
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker

print("=== Testing Application Models ===\n")

# Import the application's Base and models
from app.db.base_class import Base
from app.models.user import User
from app.models.project import Project, ProjectMember
from app.models.task import Task, Label, TaskLabel
from app.models.comment import Comment

# Create engine and tables
engine = create_engine(os.environ["SQLALCHEMY_DATABASE_URI"], echo=True)
print("Creating tables...")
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
    
    # Test inserting and querying data
    if not missing_tables:
        print("\nTesting data operations...")
        SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
        db = SessionLocal()
        
        try:
            # Create a test user
            test_user = User(
                email="test@example.com",
                hashed_password="hashed_password",
                full_name="Test User",
                is_active=True,
                is_superuser=False
            )
            db.add(test_user)
            db.commit()
            db.refresh(test_user)
            print("✅ Created test user")
            
            # Create a test project
            test_project = Project(
                name="Test Project",
                description="A test project",
                owner_id=test_user.id,
                is_active=True
            )
            db.add(test_project)
            db.commit()
            db.refresh(test_project)
            print("✅ Created test project")
            
            # Create a test task
            test_task = Task(
                title="Test Task",
                description="A test task",
                status="open",
                priority="medium",
                project_id=test_project.id,
                assignee_id=test_user.id,
                reporter_id=test_user.id,
                is_active=True
            )
            db.add(test_task)
            db.commit()
            db.refresh(test_task)
            print("✅ Created test task")
            
            # Verify data was saved
            user_count = db.query(User).count()
            project_count = db.query(Project).count()
            task_count = db.query(Task).count()
            
            print(f"\n✅ Database contains {user_count} users, {project_count} projects, and {task_count} tasks")
            
        except Exception as e:
            print(f"❌ Error during data operations: {e}")
            db.rollback()
        finally:
            db.close()
