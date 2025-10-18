"""Comment model."""
from sqlalchemy import Column, String, Text, ForeignKey
from sqlalchemy.orm import relationship

from app.db.base import BaseModel


class Comment(BaseModel):
    """Comment model."""
    __tablename__ = "comments"
    
    recipe_id = Column(String, ForeignKey("recipes.id"), nullable=False)
    user_id = Column(String, ForeignKey("users.id"), nullable=False)
    content = Column(Text, nullable=False)
    
    # Relationships
    recipe = relationship("Recipe", back_populates="comments")
    user = relationship("User", back_populates="comments")
