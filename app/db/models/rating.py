"""Rating model."""
from sqlalchemy import Column, String, Integer, ForeignKey, UniqueConstraint
from sqlalchemy.orm import relationship

from app.db.base import BaseModel


class Rating(BaseModel):
    """Rating model."""
    __tablename__ = "ratings"
    
    recipe_id = Column(String, ForeignKey("recipes.id"), nullable=False)
    user_id = Column(String, ForeignKey("users.id"), nullable=False)
    rating = Column(Integer, nullable=False)  # 1-5 stars
    
    # Relationships
    recipe = relationship("Recipe", back_populates="ratings")
    user = relationship("User", back_populates="ratings")
    
    # Unique constraint: one rating per user per recipe
    __table_args__ = (
        UniqueConstraint('recipe_id', 'user_id', name='unique_recipe_user_rating'),
    )
