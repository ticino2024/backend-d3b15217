"""Rating service for business logic."""

from typing import Optional, List
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, update
from fastapi import HTTPException, status

from app.db.models.rating import Rating
from app.db.models.recipe import Recipe
from app.db.models.user import User
from app.schemas.rating import RatingCreate, RatingUpdate


class RatingService:
    """Rating service."""
    
    def __init__(self, db: AsyncSession):
        self.db = db
    
    async def create_rating(self, rating_data: RatingCreate, recipe_id: str, user_id: str) -> Rating:
        """Create a new rating."""
        # Verify recipe exists
        result = await self.db.execute(
            select(Recipe).where(Recipe.id == recipe_id, Recipe.is_active == True)
        )
        recipe = result.scalar_one_or_none()
        
        if not recipe:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Recipe not found"
            )
        
        # Check if user already rated this recipe
        result = await self.db.execute(
            select(Rating).where(
                Rating.recipe_id == recipe_id,
                Rating.user_id == user_id
            )
        )
        existing_rating = result.scalar_one_or_none()
        
        if existing_rating:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="You have already rated this recipe"
            )
        
        # Create rating
        rating = Rating(
            rating=rating_data.rating,
            comment=rating_data.comment,
            recipe_id=recipe_id,
            user_id=user_id,
        )
        
        self.db.add(rating)
        await self.db.flush()
        await self.db.refresh(rating)
        
        return rating
    
    async def get_rating_by_id(self, rating_id: str) -> Optional[Rating]:
        """Get rating by ID."""
        result = await self.db.execute(
            select(Rating).where(Rating.id == rating_id)
        )
        return result.scalar_one_or_none()
    
    async def update_rating(self, rating_id: str, rating_data: RatingUpdate, user_id: str) -> Optional[Rating]:
        """Update rating."""
        rating = await self.get_rating_by_id(rating_id)
        
        if not rating:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Rating not found"
            )
        
        # Check if user owns this rating
        if rating.user_id != user_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Not authorized to update this rating"
            )
        
        # Update fields
        update_data = rating_data.model_dump(exclude_unset=True)
        if update_data:
            await self.db.execute(
                update(Rating)
                .where(Rating.id == rating_id)
                .values(**update_data)
            )
            await self.db.commit()
            await self.db.refresh(rating)
        
        return rating
    
    async def delete_rating(self, rating_id: str, user_id: str) -> bool:
        """Delete rating."""
        rating = await self.get_rating_by_id(rating_id)
        
        if not rating:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Rating not found"
            )
        
        # Check if user owns this rating
        if rating.user_id != user_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Not authorized to delete this rating"
            )
        
        await self.db.delete(rating)
        await self.db.commit()
        
        return True
    
    async def get_recipe_ratings(self, recipe_id: str, skip: int = 0, limit: int = 100) -> tuple[List[Rating], int]:
        """Get ratings for a recipe."""
        # Get total count
        count_result = await self.db.execute(
            select(func.count(Rating.id)).where(Rating.recipe_id == recipe_id)
        )
        total = count_result.scalar() or 0
        
        # Get ratings
        result = await self.db.execute(
            select(Rating)
            .where(Rating.recipe_id == recipe_id)
            .offset(skip)
            .limit(limit)
            .order_by(Rating.created_at.desc())
        )
        ratings = result.scalars().all()
        
        return list(ratings), total
    
    async def get_user_ratings(self, user_id: str, skip: int = 0, limit: int = 100) -> tuple[List[Rating], int]:
        """Get ratings by a user."""
        # Get total count
        count_result = await self.db.execute(
            select(func.count(Rating.id)).where(Rating.user_id == user_id)
        )
        total = count_result.scalar() or 0
        
        # Get ratings
        result = await self.db.execute(
            select(Rating)
            .where(Rating.user_id == user_id)
            .offset(skip)
            .limit(limit)
            .order_by(Rating.created_at.desc())
        )
        ratings = result.scalars().all()
        
        return list(ratings), total
