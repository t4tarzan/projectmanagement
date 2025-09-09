from sqlalchemy import Boolean, Column, Integer, String, DateTime, func
from sqlalchemy.orm import relationship
from app.db.base_class import Base
from datetime import datetime

class User(Base):
    """User model for authentication and authorization"""
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True, index=True, nullable=False)
    hashed_password = Column(String, nullable=False)
    full_name = Column(String, nullable=False)
    is_active = Column(Boolean(), default=True)
    is_superuser = Column(Boolean(), default=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    projects = relationship("Project", back_populates="owner")
    tasks = relationship(
        "Task", 
        foreign_keys="Task.assignee_id",
        back_populates="assignee"
    )
    assigned_tasks = relationship(
        "Task", 
        foreign_keys="[Task.assignee_id]",
        back_populates="assignee",
        overlaps="tasks"
    )
    reported_tasks = relationship(
        "Task", 
        foreign_keys="[Task.reporter_id]",
        back_populates="reporter"
    )
    comments = relationship("Comment", back_populates="author")

    def __repr__(self):
        return f"<User {self.email}>"
