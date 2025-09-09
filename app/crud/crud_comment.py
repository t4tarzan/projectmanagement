from typing import List, Optional

from sqlalchemy.orm import Session

from app.crud.base import CRUDBase
from app.models import Comment, User
from app.schemas.comment import CommentCreate, CommentUpdate

class CRUDComment(CRUDBase[Comment, CommentCreate, CommentUpdate]):
    """CRUD operations for Comment model."""

    def get_multi_by_task(
        self, db: Session, *, task_id: int, skip: int = 0, limit: int = 100
    ) -> List[Comment]:
        """Get comments for a specific task, ordered by creation date (newest first)."""
        return (
            db.query(self.model)
            .filter(Comment.task_id == task_id)
            .order_by(Comment.created_at.desc())
            .offset(skip)
            .limit(limit)
            .all()
        )

    def get_multi_by_author(
        self, db: Session, *, author_id: int, skip: int = 0, limit: int = 100
    ) -> List[Comment]:
        """Get comments by a specific author."""
        return (
            db.query(self.model)
            .filter(Comment.author_id == author_id)
            .order_by(Comment.created_at.desc())
            .offset(skip)
            .limit(limit)
            .all()
        )

    def create_with_author(
        self, db: Session, *, obj_in: CommentCreate, author_id: int
    ) -> Comment:
        """Create a new comment with the specified author."""
        db_obj = Comment(
            **obj_in.dict(),
            author_id=author_id,
        )
        db.add(db_obj)
        db.commit()
        db.refresh(db_obj)
        return db_obj

    def update(
        self, db: Session, *, db_obj: Comment, obj_in: CommentUpdate
    ) -> Comment:
        """Update a comment and mark it as edited."""
        update_data = obj_in.dict(exclude_unset=True)
        
        # Mark as edited
        update_data["is_edited"] = True
        
        for field, value in update_data.items():
            setattr(db_obj, field, value)
        
        db.add(db_obj)
        db.commit()
        db.refresh(db_obj)
        return db_obj

    def get_comment_author(self, db: Session, comment_id: int) -> Optional[User]:
        """Get the author of a comment."""
        comment = db.query(Comment).filter(Comment.id == comment_id).first()
        if not comment:
            return None
        return comment.author

    def is_author(self, db: Session, comment_id: int, user_id: int) -> bool:
        """Check if a user is the author of a comment."""
        comment = db.query(Comment).filter(Comment.id == comment_id).first()
        if not comment:
            return False
        return comment.author_id == user_id


# Create a singleton instance
comment = CRUDComment(Comment)
