"""Rating schemas."""

from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field


class RatingCreate(BaseModel):
    """Rating creation schema."""
    rating: int = Field(..., ge=1, le=5, description="Rating value (1-5 stars)")
    comment: Optional[str] = Field(None, max_length=1000, description="Optional comment")


class RatingUpdate(BaseModel):
    """Rating update schema."""
    rating: Optional[int] = Field(None, ge=1, le=5, description="Rating value (1-5 stars)")
    comment: Optional[str] = Field(None, max_length=1000, description="Optional comment")


class RatingResponse(BaseModel):
    """Rating response schema."""
    id: str = Field(..., description="Rating ID")
    rating: int = Field(..., description="Rating value")
    comment: Optional[str] = Field(None, description="Rating comment")
    user_id: str = Field(..., description="User ID")
    user_name: str = Field(..., description="User name")
    recipe_id: str = Field(..., description="Recipe ID")
    created_at: datetime = Field(..., description="Creation timestamp")
    updated_at: Optional[datetime] = Field(None, description="Last update timestamp")
    
    model_config = {"from_attributes": True}
