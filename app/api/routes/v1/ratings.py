"""Rating management endpoints."""

from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession
from math import ceil

from app.schemas.rating import RatingCreate, RatingUpdate, RatingResponse
from app.schemas.common import PaginatedResponse
from app.services.rating_service import RatingService
from app.services.recipe_service import RecipeService
from app.services.user_service import UserService
from app.db.session import get_db
from app.api.deps import get_current_active_user
from app.db.models.user import User
from app.core.config import settings

router = APIRouter(prefix="/ratings", tags=["Ratings"])


@router.post(
    "/recipes/{recipe_id}",
    response_model=RatingResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create rating",
    description="Create a new rating for a recipe"
)
async def create_rating(
    recipe_id: str,
    rating_data: RatingCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
) -> RatingResponse:
    """Create a new rating."""
    rating_service = RatingService(db)
    rating = await rating_service.create_rating(rating_data, recipe_id, current_user.id)
    
    # Update recipe ratings
    recipe_service = RecipeService(db)
    await recipe_service.update_recipe_ratings(recipe_id)
    
    return RatingResponse(
        id=rating.id,
        rating=rating.rating,
        comment=rating.comment,
        user_id=rating.user_id,
        user_name=current_user.name,
        recipe_id=rating.recipe_id,
        created_at=rating.created_at,
        updated_at=rating.updated_at
    )


@router.get(
    "/recipes/{recipe_id}",
    response_model=PaginatedResponse[RatingResponse],
    summary="Get recipe ratings",
    description="Get all ratings for a specific recipe"
)
async def get_recipe_ratings(
    recipe_id: str,
    page: int = Query(1, ge=1, description="Page number"),
    size: int = Query(settings.DEFAULT_PAGE_SIZE, ge=1, le=settings.MAX_PAGE_SIZE, description="Page size"),
    db: AsyncSession = Depends(get_db)
) -> PaginatedResponse[RatingResponse]:
    """Get ratings for a recipe."""
    rating_service = RatingService(db)
    user_service = UserService(db)
    
    skip = (page - 1) * size
    ratings, total = await rating_service.get_recipe_ratings(recipe_id, skip=skip, limit=size)
    
    rating_responses = []
    for rating in ratings:
        user = await user_service.get_user_by_id(rating.user_id)
        rating_responses.append(RatingResponse(
            id=rating.id,
            rating=rating.rating,
            comment=rating.comment,
            user_id=rating.user_id,
            user_name=user.name if user else "Unknown",
            recipe_id=rating.recipe_id,
            created_at=rating.created_at,
            updated_at=rating.updated_at
        ))
    
    return PaginatedResponse(
        data=rating_responses,
        total=total,
        page=page,
        size=size,
        pages=ceil(total / size) if total > 0 else 0
    )


@router.get(
    "/users/me",
    response_model=PaginatedResponse[RatingResponse],
    summary="Get my ratings",
    description="Get all ratings by the current user"
)
async def get_my_ratings(
    page: int = Query(1, ge=1, description="Page number"),
    size: int = Query(settings.DEFAULT_PAGE_SIZE, ge=1, le=settings.MAX_PAGE_SIZE, description="Page size"),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
) -> PaginatedResponse[RatingResponse]:
    """Get current user's ratings."""
    rating_service = RatingService(db)
    
    skip = (page - 1) * size
    ratings, total = await rating_service.get_user_ratings(current_user.id, skip=skip, limit=size)
    
    rating_responses = []
    for rating in ratings:
        rating_responses.append(RatingResponse(
            id=rating.id,
            rating=rating.rating,
            comment=rating.comment,
            user_id=rating.user_id,
            user_name=current_user.name,
            recipe_id=rating.recipe_id,
            created_at=rating.created_at,
            updated_at=rating.updated_at
        ))
    
    return PaginatedResponse(
        data=rating_responses,
        total=total,
        page=page,
        size=size,
        pages=ceil(total / size) if total > 0 else 0
    )


@router.put(
    "/{rating_id}",
    response_model=RatingResponse,
    summary="Update rating",
    description="Update a rating"
)
async def update_rating(
    rating_id: str,
    rating_data: RatingUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
) -> RatingResponse:
    """Update rating."""
    rating_service = RatingService(db)
    rating = await rating_service.update_rating(rating_id, rating_data, current_user.id)
    
    # Update recipe ratings
    recipe_service = RecipeService(db)
    await recipe_service.update_recipe_ratings(rating.recipe_id)
    
    return RatingResponse(
        id=rating.id,
        rating=rating.rating,
        comment=rating.comment,
        user_id=rating.user_id,
        user_name=current_user.name,
        recipe_id=rating.recipe_id,
        created_at=rating.created_at,
        updated_at=rating.updated_at
    )


@router.delete(
    "/{rating_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete rating",
    description="Delete a rating"
)
async def delete_rating(
    rating_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Delete rating."""
    rating_service = RatingService(db)
    rating = await rating_service.get_rating_by_id(rating_id)
    
    if rating:
        recipe_id = rating.recipe_id
        await rating_service.delete_rating(rating_id, current_user.id)
        
        # Update recipe ratings
        recipe_service = RecipeService(db)
        await recipe_service.update_recipe_ratings(recipe_id)
