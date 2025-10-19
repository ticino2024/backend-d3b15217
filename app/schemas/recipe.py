"""Recipe schemas."""

from datetime import datetime
from typing import Optional, List
from pydantic import BaseModel, Field, field_validator


class RecipeCreate(BaseModel):
    """Recipe creation schema."""
    title: str = Field(..., min_length=1, max_length=200, description="Recipe title")
    description: str = Field(..., min_length=1, description="Recipe description")
    ingredients: List[str] = Field(..., min_items=1, description="List of ingredients")
    instructions: List[str] = Field(..., min_items=1, description="List of instructions")
    prep_time: int = Field(..., gt=0, description="Preparation time in minutes")
    cook_time: int = Field(..., gt=0, description="Cooking time in minutes")
    servings: int = Field(..., gt=0, description="Number of servings")
    difficulty: str = Field(..., description="Difficulty level: easy, medium, hard")
    cuisine: Optional[str] = Field(None, max_length=50, description="Cuisine type")
    category: Optional[str] = Field(None, max_length=50, description="Recipe category")
    image_url: Optional[str] = Field(None, max_length=500, description="Image URL")
    
    @field_validator('difficulty')
    @classmethod
    def validate_difficulty(cls, v: str) -> str:
        """Validate difficulty level."""
        valid_difficulties = ['easy', 'medium', 'hard']
        if v.lower() not in valid_difficulties:
            raise ValueError(f'Difficulty must be one of: {", ".join(valid_difficulties)}')
        return v.lower()


class RecipeUpdate(BaseModel):
    """Recipe update schema."""
    title: Optional[str] = Field(None, min_length=1, max_length=200, description="Recipe title")
    description: Optional[str] = Field(None, min_length=1, description="Recipe description")
    ingredients: Optional[List[str]] = Field(None, min_items=1, description="List of ingredients")
    instructions: Optional[List[str]] = Field(None, min_items=1, description="List of instructions")
    prep_time: Optional[int] = Field(None, gt=0, description="Preparation time in minutes")
    cook_time: Optional[int] = Field(None, gt=0, description="Cooking time in minutes")
    servings: Optional[int] = Field(None, gt=0, description="Number of servings")
    difficulty: Optional[str] = Field(None, description="Difficulty level: easy, medium, hard")
    cuisine: Optional[str] = Field(None, max_length=50, description="Cuisine type")
    category: Optional[str] = Field(None, max_length=50, description="Recipe category")
    image_url: Optional[str] = Field(None, max_length=500, description="Image URL")
    
    @field_validator('difficulty')
    @classmethod
    def validate_difficulty(cls, v: Optional[str]) -> Optional[str]:
        """Validate difficulty level."""
        if v is not None:
            valid_difficulties = ['easy', 'medium', 'hard']
            if v.lower() not in valid_difficulties:
                raise ValueError(f'Difficulty must be one of: {", ".join(valid_difficulties)}')
            return v.lower()
        return v


class RecipeResponse(BaseModel):
    """Recipe response schema."""
    id: str = Field(..., description="Recipe ID")
    title: str = Field(..., description="Recipe title")
    description: str = Field(..., description="Recipe description")
    ingredients: List[str] = Field(..., description="List of ingredients")
    instructions: List[str] = Field(..., description="List of instructions")
    prep_time: int = Field(..., description="Preparation time in minutes")
    cook_time: int = Field(..., description="Cooking time in minutes")
    servings: int = Field(..., description="Number of servings")
    difficulty: str = Field(..., description="Difficulty level")
    cuisine: Optional[str] = Field(None, description="Cuisine type")
    category: Optional[str] = Field(None, description="Recipe category")
    image_url: Optional[str] = Field(None, description="Image URL")
    author_id: str = Field(..., description="Author user ID")
    author_name: str = Field(..., description="Author name")
    average_rating: float = Field(..., description="Average rating")
    rating_count: int = Field(..., description="Number of ratings")
    is_active: bool = Field(..., description="Active status")
    created_at: datetime = Field(..., description="Creation timestamp")
    updated_at: Optional[datetime] = Field(None, description="Last update timestamp")
    
    model_config = {"from_attributes": True}


class RecipeSearchParams(BaseModel):
    """Recipe search parameters."""
    query: Optional[str] = Field(None, description="Search query")
    cuisine: Optional[str] = Field(None, description="Filter by cuisine")
    category: Optional[str] = Field(None, description="Filter by category")
    difficulty: Optional[str] = Field(None, description="Filter by difficulty")
    min_rating: Optional[float] = Field(None, ge=0, le=5, description="Minimum average rating")
    author_id: Optional[str] = Field(None, description="Filter by author ID")
