"""Rating management endpoints."""
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from typing import List

from app.db.session import get_db
from app.db.models.user import User
from app.db.models.recipe import Recipe
from app.db.models.rating import Rating
from app.schemas.rating import RatingCreate, RatingUpdate, RatingResponse
from app.api.deps import get_current_user


router = APIRouter()


@router.post(
    "/",
    response_model=RatingResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create a rating",
    description="Create a new rating for a recipe"
)
async def create_rating(
    rating_data: RatingCreate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
) -> RatingResponse:
    """Create a new rating."""
    # Check if recipe exists
    result = await db.execute(select(Recipe).where(Recipe.id == rating_data.recipe_id))
    recipe = result.scalar_one_or_none()
    
    if not recipe or not recipe.is_active:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Recipe not found"
        )
    
    # Check if user already rated this recipe
    result = await db.execute(
        select(Rating).where(
            Rating.recipe_id == rating_data.recipe_id,
            Rating.user_id == current_user.id
        )
    )
    existing_rating = result.scalar_one_or_none()
    
    if existing_rating:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="You have already rated this recipe. Use PUT to update your rating."
        )
    
    # Create rating
    new_rating = Rating(
        recipe_id=rating_data.recipe_id,
        user_id=current_user.id,
        rating=rating_data.rating
    )
    
    db.add(new_rating)
    
    # Update recipe average rating
    await update_recipe_rating(db, rating_data.recipe_id)
    
    await db.commit()
    await db.refresh(new_rating)
    
    return RatingResponse.model_validate(new_rating)


@router.put(
    "/{rating_id}",
    response_model=RatingResponse,
    summary="Update rating",
    description="Update an existing rating"
)
async def update_rating(
    rating_id: str,
    rating_data: RatingUpdate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
) -> RatingResponse:
    """Update rating."""
    result = await db.execute(select(Rating).where(Rating.id == rating_id))
    rating = result.scalar_one_or_none()
    
    if not rating:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Rating not found"
        )
    
    # Check if user owns this rating
    if rating.user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You can only update your own ratings"
        )
    
    # Update rating
    rating.rating = rating_data.rating
    
    # Update recipe average rating
    await update_recipe_rating(db, rating.recipe_id)
    
    await db.commit()
    await db.refresh(rating)
    
    return RatingResponse.model_validate(rating)


@router.delete(
    "/{rating_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete rating",
    description="Delete a rating"
)
async def delete_rating(
    rating_id: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Delete rating."""
    result = await db.execute(select(Rating).where(Rating.id == rating_id))
    rating = result.scalar_one_or_none()
    
    if not rating:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Rating not found"
        )
    
    # Check if user owns this rating
    if rating.user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You can only delete your own ratings"
        )
    
    recipe_id = rating.recipe_id
    await db.delete(rating)
    
    # Update recipe average rating
    await update_recipe_rating(db, recipe_id)
    
    await db.commit()


@router.get(
    "/recipe/{recipe_id}",
    response_model=List[RatingResponse],
    summary="Get recipe ratings",
    description="Get all ratings for a specific recipe"
)
async def get_recipe_ratings(
    recipe_id: str,
    skip: int = Query(0, ge=0),
    limit: int = Query(10, ge=1, le=100),
    db: AsyncSession = Depends(get_db)
) -> List[RatingResponse]:
    """Get recipe ratings."""
    result = await db.execute(
        select(Rating)
        .where(Rating.recipe_id == recipe_id)
        .offset(skip)
        .limit(limit)
    )
    ratings = result.scalars().all()
    
    return [RatingResponse.model_validate(rating) for rating in ratings]


@router.get(
    "/user/me",
    response_model=List[RatingResponse],
    summary="Get my ratings",
    description="Get all ratings created by the current user"
)
async def get_my_ratings(
    skip: int = Query(0, ge=0),
    limit: int = Query(10, ge=1, le=100),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
) -> List[RatingResponse]:
    """Get my ratings."""
    result = await db.execute(
        select(Rating)
        .where(Rating.user_id == current_user.id)
        .offset(skip)
        .limit(limit)
    )
    ratings = result.scalars().all()
    
    return [RatingResponse.model_validate(rating) for rating in ratings]


async def update_recipe_rating(db: AsyncSession, recipe_id: str):
    """Update recipe average rating and count."""
    # Calculate average rating
    result = await db.execute(
        select(func.avg(Rating.rating), func.count(Rating.id))
        .where(Rating.recipe_id == recipe_id)
    )
    avg_rating, count = result.one()
    
    # Update recipe
    recipe_result = await db.execute(select(Recipe).where(Recipe.id == recipe_id))
    recipe = recipe_result.scalar_one_or_none()
    
    if recipe:
        recipe.average_rating = float(avg_rating) if avg_rating else 0.0
        recipe.rating_count = count or 0
