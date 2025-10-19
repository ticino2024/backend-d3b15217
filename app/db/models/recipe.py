"""Recipe database model."""

from sqlalchemy import Column, String, Text, Integer, Float, ForeignKey, Index
from sqlalchemy.orm import relationship

from app.db.base import BaseModel


class Recipe(BaseModel):
    """Recipe model."""
    
    __tablename__ = "recipes"
    
    title = Column(String(200), nullable=False, index=True)
    description = Column(Text, nullable=False)
    ingredients = Column(Text, nullable=False)  # JSON string
    instructions = Column(Text, nullable=False)  # JSON string
    prep_time = Column(Integer, nullable=False)  # in minutes
    cook_time = Column(Integer, nullable=False)  # in minutes
    servings = Column(Integer, nullable=False)
    difficulty = Column(String(20), nullable=False)  # easy, medium, hard
    cuisine = Column(String(50), index=True)
    category = Column(String(50), index=True)  # breakfast, lunch, dinner, dessert, etc.
    image_url = Column(String(500))
    
    # Author relationship
    author_id = Column(String, ForeignKey("users.id"), nullable=False)
    author = relationship("User", back_populates="recipes")
    
    # Ratings relationship
    ratings = relationship("Rating", back_populates="recipe", cascade="all, delete-orphan")
    
    # Computed fields (will be calculated from ratings)
    average_rating = Column(Float, default=0.0)
    rating_count = Column(Integer, default=0)
    
    __table_args__ = (
        Index('idx_recipe_search', 'title', 'cuisine', 'category'),
    )
