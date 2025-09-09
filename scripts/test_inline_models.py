import os
import sys
from pathlib import Path
from datetime import datetime
from sqlalchemy import (
    create_engine, Column, Integer, String, DateTime, Boolean, 
    ForeignKey, Enum, Text, Date, MetaData, Table
)
from sqlalchemy.orm import relationship, sessionmaker, declarative_base
from sqlalchemy.ext.declarative import declared_attr
from enum import Enum as PyEnum

# Add project root to path
sys.path.append(str(Path(__file__).parent.parent))

# Setup test database
TEST_DB = str(Path(__file__).parent.parent / "inline_models_test.db")
if os.path.exists(TEST_DB):
    os.unlink(TEST_DB)

# Set environment variable for test database
os.environ["SQLALCHEMY_DATABASE_URI"] = f"sqlite:///{TEST_DB}"

print("=== Testing Inline Models ===\n")

# Naming convention for constraints
convention = {
    "ix": 'ix_%(column_0_label)s',
    "uq": "uq_%(table_name)s_%(column_0_name)s",
    "ck": "ck_%(table_name)s_%(constraint_name)s",
    "fk": "fk_%(table_name)s_%(column_0_name)s_%(referred_table_name)s",
    "pk": "pk_%(table_name)s"
}

# Create metadata with naming convention
metadata = MetaData(naming_convention=convention)

# Create a base class for all database models
class CustomBase:
    """Custom base class for all models."""
    
    @declared_attr
    def __tablename__(cls):
        """Generate __tablename__ automatically based on class name."""
        import re
        name = re.sub('(.)([A-Z][a-z]+)', r'\1_\2', cls.__name__)
        name = re.sub('([a-z0-9])([A-Z])', r'\1_\2', name).lower()
        if not name.endswith('s'):
            name += 's'
        return name
    
    id = Column(Integer, primary_key=True, index=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)

# Create the declarative base with our custom base class and metadata
Base = declarative_base(metadata=metadata, cls=CustomBase)

# Define enums
class TaskStatus(str, PyEnum):
    TODO = "todo"
    IN_PROGRESS = "in_progress"
    IN_REVIEW = "in_review"
    DONE = "done"

class TaskPriority(str, PyEnum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"

# Define models
class User(Base):
    __tablename__ = 'users'
    
    email = Column(String(255), unique=True, index=True, nullable=False)
    hashed_password = Column(String(255), nullable=False)
    full_name = Column(String(100), nullable=False)
    is_active = Column(Boolean, default=True, nullable=False)
    is_superuser = Column(Boolean, default=False, nullable=False)

class Project(Base):
    __tablename__ = 'projects'
    
    name = Column(String(100), nullable=False)
    description = Column(Text, nullable=True)
    owner_id = Column(Integer, ForeignKey('users.id'), nullable=False)
    is_active = Column(Boolean, default=True, nullable=False)
    
    # Relationships
    owner = relationship("User", back_populates="owned_projects")
    members = relationship("ProjectMember", back_populates="project")
    tasks = relationship("Task", back_populates="project")
    labels = relationship("Label", back_populates="project")

# Add the back-reference to User
User.owned_projects = relationship("Project", back_populates="owner")

class ProjectMember(Base):
    __tablename__ = 'project_members'
    
    project_id = Column(Integer, ForeignKey('projects.id'), primary_key=True)
    user_id = Column(Integer, ForeignKey('users.id'), primary_key=True)
    role = Column(String(50), nullable=False, default="member")
    joined_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    
    # Relationships
    project = relationship("Project", back_populates="members")
    user = relationship("User")

class Task(Base):
    __tablename__ = 'tasks'
    
    title = Column(String(255), nullable=False)
    description = Column(Text, nullable=True)
    status = Column(Enum(TaskStatus), default=TaskStatus.TODO, nullable=False)
    priority = Column(Enum(TaskPriority), default=TaskPriority.MEDIUM, nullable=False)
    due_date = Column(Date, nullable=True)
    project_id = Column(Integer, ForeignKey('projects.id'), nullable=False)
    assignee_id = Column(Integer, ForeignKey('users.id'), nullable=True)
    reporter_id = Column(Integer, ForeignKey('users.id'), nullable=False)
    is_active = Column(Boolean, default=True, nullable=False)
    
    # Relationships
    project = relationship("Project", back_populates="tasks")
    assignee = relationship("User", foreign_keys=[assignee_id])
    reporter = relationship("User", foreign_keys=[reporter_id])
    comments = relationship("Comment", back_populates="task")
    labels = relationship("TaskLabel", back_populates="task")

class Label(Base):
    __tablename__ = 'labels'
    
    name = Column(String(50), nullable=False)
    color = Column(String(20), nullable=False, default="#000000")
    project_id = Column(Integer, ForeignKey('projects.id'), nullable=False)
    
    # Relationships
    project = relationship("Project", back_populates="labels")
    tasks = relationship("TaskLabel", back_populates="label")

class TaskLabel(Base):
    __tablename__ = 'task_labels'
    
    task_id = Column(Integer, ForeignKey('tasks.id'), primary_key=True)
    label_id = Column(Integer, ForeignKey('labels.id'), primary_key=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    
    # Relationships
    task = relationship("Task", back_populates="labels")
    label = relationship("Label", back_populates="tasks")

class Comment(Base):
    __tablename__ = 'comments'
    
    content = Column(Text, nullable=False)
    task_id = Column(Integer, ForeignKey('tasks.id'), nullable=False)
    author_id = Column(Integer, ForeignKey('users.id'), nullable=False)
    is_edited = Column(Boolean, default=False, nullable=False)
    
    # Relationships
    task = relationship("Task", back_populates="comments")
    author = relationship("User")

# Create engine and tables
print("Creating engine and tables...")
engine = create_engine(os.environ["SQLALCHEMY_DATABASE_URI"], echo=True)

# Print metadata before creating tables
print("\n=== Metadata before create_all ===")
print(f"Number of tables in metadata: {len(metadata.tables)}")
print("Tables in metadata:", list(metadata.tables.keys()))

# Create all tables
Base.metadata.create_all(engine)

# Verify tables were created
print("\n=== Verifying database tables ===")
from sqlalchemy import text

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
