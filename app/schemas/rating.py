"""Rating schemas."""
from pydantic import BaseModel, Field
from datetime import datetime


class RatingCreate(BaseModel):
    """Rating creation schema."""
    recipe_id: str = Field(..., description="Recipe ID")
    rating: int = Field(..., ge=1, le=5, description="Rating value (1-5 stars)")


class RatingUpdate(BaseModel):
    """Rating update schema."""
    rating: int = Field(..., ge=1, le=5, description="Rating value (1-5 stars)")


class RatingResponse(BaseModel):
    """Rating response schema."""
    id: str = Field(..., description="Rating ID")
    recipe_id: str = Field(..., description="Recipe ID")
    user_id: str = Field(..., description="User ID")
    rating: int = Field(..., description="Rating value")
    created_at: datetime = Field(..., description="Creation timestamp")
    
    class Config:
        from_attributes = True
