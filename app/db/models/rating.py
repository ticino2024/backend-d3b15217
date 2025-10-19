"""Rating database model."""

from sqlalchemy import Column, String, Integer, Text, ForeignKey, UniqueConstraint
from sqlalchemy.orm import relationship

from app.db.base import BaseModel


class Rating(BaseModel):
    """Rating model."""
    
    __tablename__ = "ratings"
    
    rating = Column(Integer, nullable=False)  # 1-5 stars
    comment = Column(Text)
    
    # User relationship
    user_id = Column(String, ForeignKey("users.id"), nullable=False)
    user = relationship("User", back_populates="ratings")
    
    # Recipe relationship
    recipe_id = Column(String, ForeignKey("recipes.id"), nullable=False)
    recipe = relationship("Recipe", back_populates="ratings")
    
    __table_args__ = (
        UniqueConstraint('user_id', 'recipe_id', name='unique_user_recipe_rating'),
    )
