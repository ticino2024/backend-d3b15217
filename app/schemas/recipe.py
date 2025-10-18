"""Recipe schemas."""
from pydantic import BaseModel, Field, validator
from datetime import datetime
from typing import Optional

from app.db.models.recipe import RecipeCategory


class RecipeCreate(BaseModel):
    """Recipe creation schema."""
    title: str = Field(..., min_length=1, max_length=200, description="Recipe title")
    description: str = Field(..., min_length=10, description="Recipe description")
    ingredients: str = Field(..., min_length=10, description="Recipe ingredients")
    instructions: str = Field(..., min_length=10, description="Recipe instructions")
    prep_time: int = Field(..., ge=0, description="Preparation time in minutes")
    cook_time: int = Field(..., ge=0, description="Cooking time in minutes")
    servings: int = Field(..., ge=1, description="Number of servings")
    category: RecipeCategory = Field(..., description="Recipe category")
    image_url: Optional[str] = Field(None, max_length=500, description="Recipe image URL")
    
    @validator('title')
    def validate_title(cls, v):
        """Validate title is not empty."""
        return v.strip()


class RecipeUpdate(BaseModel):
    """Recipe update schema."""
    title: Optional[str] = Field(None, min_length=1, max_length=200, description="Recipe title")
    description: Optional[str] = Field(None, min_length=10, description="Recipe description")
    ingredients: Optional[str] = Field(None, min_length=10, description="Recipe ingredients")
    instructions: Optional[str] = Field(None, min_length=10, description="Recipe instructions")
    prep_time: Optional[int] = Field(None, ge=0, description="Preparation time in minutes")
    cook_time: Optional[int] = Field(None, ge=0, description="Cooking time in minutes")
    servings: Optional[int] = Field(None, ge=1, description="Number of servings")
    category: Optional[RecipeCategory] = Field(None, description="Recipe category")
    image_url: Optional[str] = Field(None, max_length=500, description="Recipe image URL")


class RecipeResponse(BaseModel):
    """Recipe response schema."""
    id: str = Field(..., description="Recipe ID")
    title: str = Field(..., description="Recipe title")
    description: str = Field(..., description="Recipe description")
    ingredients: str = Field(..., description="Recipe ingredients")
    instructions: str = Field(..., description="Recipe instructions")
    prep_time: int = Field(..., description="Preparation time in minutes")
    cook_time: int = Field(..., description="Cooking time in minutes")
    servings: int = Field(..., description="Number of servings")
    category: RecipeCategory = Field(..., description="Recipe category")
    image_url: Optional[str] = Field(None, description="Recipe image URL")
    author_id: str = Field(..., description="Author ID")
    average_rating: float = Field(..., description="Average rating")
    rating_count: int = Field(..., description="Number of ratings")
    is_active: bool = Field(..., description="Recipe active status")
    created_at: datetime = Field(..., description="Creation timestamp")
    updated_at: Optional[datetime] = Field(None, description="Last update timestamp")
    
    class Config:
        from_attributes = True


class RecipeSearchParams(BaseModel):
    """Recipe search parameters."""
    query: Optional[str] = Field(None, description="Search query")
    category: Optional[RecipeCategory] = Field(None, description="Filter by category")
    min_rating: Optional[float] = Field(None, ge=0, le=5, description="Minimum rating")
    max_prep_time: Optional[int] = Field(None, ge=0, description="Maximum prep time in minutes")
    max_cook_time: Optional[int] = Field(None, ge=0, description="Maximum cook time in minutes")
