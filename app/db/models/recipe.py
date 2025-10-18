"""Recipe model."""
from sqlalchemy import Column, String, Text, Integer, ForeignKey, Enum as SQLEnum, Float
from sqlalchemy.orm import relationship
import enum

from app.db.base import BaseModel


class RecipeCategory(str, enum.Enum):
    """Recipe category enumeration."""
    BREAKFAST = "breakfast"
    LUNCH = "lunch"
    DINNER = "dinner"
    DESSERT = "dessert"
    SNACK = "snack"
    APPETIZER = "appetizer"
    BEVERAGE = "beverage"
    OTHER = "other"


class Recipe(BaseModel):
    """Recipe model."""
    __tablename__ = "recipes"
    
    title = Column(String(200), nullable=False, index=True)
    description = Column(Text, nullable=False)
    ingredients = Column(Text, nullable=False)
    instructions = Column(Text, nullable=False)
    prep_time = Column(Integer, nullable=False)  # in minutes
    cook_time = Column(Integer, nullable=False)  # in minutes
    servings = Column(Integer, nullable=False)
    category = Column(SQLEnum(RecipeCategory), nullable=False, index=True)
    image_url = Column(String(500), nullable=True)
    author_id = Column(String, ForeignKey("users.id"), nullable=False)
    average_rating = Column(Float, nullable=True, default=0.0)
    rating_count = Column(Integer, nullable=False, default=0)
    
    # Relationships
    author = relationship("User", back_populates="recipes")
    ratings = relationship("Rating", back_populates="recipe", cascade="all, delete-orphan")
    comments = relationship("Comment", back_populates="recipe", cascade="all, delete-orphan")
