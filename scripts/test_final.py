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

print("=== Testing Application Models with Application Base ===\n")

# Import the application's Base and models
print("Importing Base and models...")
from app.db.base_class import Base
from app.models.user import User
from app.models.project import Project, ProjectMember
from app.models.task import Task, Label, TaskLabel
from app.models.comment import Comment

# Import SQLAlchemy
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker

# Create engine
engine = create_engine(os.environ["SQLALCHEMY_DATABASE_URI"], echo=True)

print("\n=== Creating tables... ===")
# Create all tables
Base.metadata.create_all(engine)

# Print all registered tables
print("\nRegistered tables in Base.metadata:", list(Base.metadata.tables.keys()))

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
        print("\n=== Possible Solutions ===")
        print("1. Check that all models inherit from the correct Base class")
        print("2. Ensure all models are imported before calling create_all()")
        print("3. Verify that __tablename__ is defined in each model")
        print("4. Make sure no models have conflicting table names")
    else:
        print("\n✅ All expected tables were created!")
        
        # Test data operations
        print("\n=== Testing Data Operations ===")
        SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
        db = SessionLocal()
        
        try:
            # Create test data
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
