"""Comment schemas."""
from pydantic import BaseModel, Field
from datetime import datetime
from typing import Optional


class CommentCreate(BaseModel):
    """Comment creation schema."""
    recipe_id: str = Field(..., description="Recipe ID")
    content: str = Field(..., min_length=1, max_length=1000, description="Comment content")


class CommentUpdate(BaseModel):
    """Comment update schema."""
    content: str = Field(..., min_length=1, max_length=1000, description="Comment content")


class CommentResponse(BaseModel):
    """Comment response schema."""
    id: str = Field(..., description="Comment ID")
    recipe_id: str = Field(..., description="Recipe ID")
    user_id: str = Field(..., description="User ID")
    content: str = Field(..., description="Comment content")
    is_active: bool = Field(..., description="Comment active status")
    created_at: datetime = Field(..., description="Creation timestamp")
    updated_at: Optional[datetime] = Field(None, description="Last update timestamp")
    
    class Config:
        from_attributes = True
