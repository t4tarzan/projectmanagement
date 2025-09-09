import os
import sys
from pathlib import Path
from datetime import datetime

# Add the project root to the Python path
sys.path.append(str(Path(__file__).parent.parent))

from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker

# Import the Base class and all models
from app.db.base_class import Base
from app.models.user import User
from app.models.project import Project, ProjectMember
from app.models.task import Task, Label, TaskLabel
from app.models.comment import Comment

# Test database path
test_db_path = str(Path(__file__).parent.parent / "test_models.db")
TEST_DATABASE_URL = f"sqlite:///{test_db_path}"

def test_models():
    # Remove existing test database if it exists
    if os.path.exists(test_db_path):
        os.remove(test_db_path)
    
    print(f"\n=== Creating test database at {test_db_path} ===")
    
    # Create engine and session
    engine = create_engine(TEST_DATABASE_URL, echo=True)
    SessionLocal = sessionmaker(bind=engine)
    
    # Create tables
    print("\n=== Creating tables ===")
    Base.metadata.create_all(bind=engine)
    
    # Verify tables were created
    print("\n=== Verifying tables ===")
    with SessionLocal() as session:
        # Check if tables exist
        result = session.execute(text("SELECT name FROM sqlite_master WHERE type='table';"))
        tables = [row[0] for row in result]
        
        print("\nTables in database:")
        for table in tables:
            print(f"- {table}")
        
        # Check if all expected tables exist
        expected_tables = {'users', 'projects', 'project_members', 'tasks', 'labels', 'task_labels', 'comments'}
        missing_tables = expected_tables - set(tables)
        
        if missing_tables:
            print(f"\n❌ Missing tables: {missing_tables}")
            return False
        
        print("\n✅ All tables created successfully!")
        
        # Test creating a user
        print("\n=== Testing User model ===")
        user = User(
            email="test@example.com",
            hashed_password="hashed_password_123",
            full_name="Test User",
            is_active=True,
            is_superuser=False
        )
        session.add(user)
        session.commit()
        print(f"Created user: {user.email} (ID: {user.id})")
        
        # Test creating a project
        print("\n=== Testing Project model ===")
        project = Project(
            name="Test Project",
            description="A test project",
            owner_id=user.id,
            is_active=True
        )
        session.add(project)
        session.commit()
        print(f"Created project: {project.name} (ID: {project.id})")
        
        # Test adding a project member
        print("\n=== Testing ProjectMember model ===")
        member = ProjectMember(
            project_id=project.id,
            user_id=user.id,
            role="admin"
        )
        session.add(member)
        session.commit()
        print(f"Added member to project: {member.role}")
        
        # Test creating a task
        print("\n=== Testing Task model ===")
        task = Task(
            title="Test Task",
            description="A test task",
            status="todo",
            priority="medium",
            project_id=project.id,
            assignee_id=user.id,
            reporter_id=user.id,
            is_active=True
        )
        session.add(task)
        session.commit()
        print(f"Created task: {task.title} (ID: {task.id})")
        
        # Test creating a label
        print("\n=== Testing Label model ===")
        label = Label(
            name="bug",
            color="#ff0000",
            project_id=project.id
        )
        session.add(label)
        session.commit()
        print(f"Created label: {label.name} (ID: {label.id})")
        
        # Test creating a task-label relationship
        print("\n=== Testing TaskLabel model ===")
        task_label = TaskLabel(
            task_id=task.id,
            label_id=label.id
        )
        session.add(task_label)
        session.commit()
        print(f"Added label to task: {label.name}")
        
        # Test creating a comment
        print("\n=== Testing Comment model ===")
        comment = Comment(
            content="This is a test comment",
            task_id=task.id,
            author_id=user.id,
            is_edited=False
        )
        session.add(comment)
        session.commit()
        print(f"Created comment by user {comment.author_id} on task {comment.task_id}")
        
        # Query and verify all data
        print("\n=== Verifying data ===")
        user_count = session.query(User).count()
        project_count = session.query(Project).count()
        task_count = session.query(Task).count()
        
        print(f"Users: {user_count}")
        print(f"Projects: {project_count}")
        print(f"Tasks: {task_count}")
        
        if user_count == 1 and project_count == 1 and task_count == 1:
            print("\n✅ All models work correctly!")
            return True
        else:
            print("\n❌ Some models failed to save data correctly!")
            return False

if __name__ == "__main__":
    print("Testing database models...")
    success = test_models()
    
    if success:
        print("\n✅ All tests passed successfully!")
    else:
        print("\n❌ Some tests failed!")
        sys.exit(1)
