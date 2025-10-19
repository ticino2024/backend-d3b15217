"""Recipe management endpoints."""

import json
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession
from math import ceil

from app.schemas.recipe import RecipeCreate, RecipeUpdate, RecipeResponse, RecipeSearchParams
from app.schemas.common import PaginatedResponse
from app.services.recipe_service import RecipeService
from app.db.session import get_db
from app.api.deps import get_current_active_user
from app.db.models.user import User
from app.core.config import settings

router = APIRouter(prefix="/recipes", tags=["Recipes"])


@router.post(
    "",
    response_model=RecipeResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create recipe",
    description="Create a new recipe"
)
async def create_recipe(
    recipe_data: RecipeCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
) -> RecipeResponse:
    """Create a new recipe."""
    recipe_service = RecipeService(db)
    recipe = await recipe_service.create_recipe(recipe_data, current_user.id)
    
    return RecipeResponse(
        id=recipe.id,
        title=recipe.title,
        description=recipe.description,
        ingredients=json.loads(recipe.ingredients),
        instructions=json.loads(recipe.instructions),
        prep_time=recipe.prep_time,
        cook_time=recipe.cook_time,
        servings=recipe.servings,
        difficulty=recipe.difficulty,
        cuisine=recipe.cuisine,
        category=recipe.category,
        image_url=recipe.image_url,
        author_id=recipe.author_id,
        author_name=current_user.name,
        average_rating=recipe.average_rating,
        rating_count=recipe.rating_count,
        is_active=recipe.is_active,
        created_at=recipe.created_at,
        updated_at=recipe.updated_at
    )


@router.get(
    "",
    response_model=PaginatedResponse[RecipeResponse],
    summary="List recipes",
    description="Get a paginated list of all recipes"
)
async def list_recipes(
    page: int = Query(1, ge=1, description="Page number"),
    size: int = Query(settings.DEFAULT_PAGE_SIZE, ge=1, le=settings.MAX_PAGE_SIZE, description="Page size"),
    db: AsyncSession = Depends(get_db)
) -> PaginatedResponse[RecipeResponse]:
    """List all recipes."""
    recipe_service = RecipeService(db)
    skip = (page - 1) * size
    recipes, total = await recipe_service.list_recipes(skip=skip, limit=size)
    
    recipe_responses = []
    for recipe in recipes:
        # Get author name
        from app.services.user_service import UserService
        user_service = UserService(db)
        author = await user_service.get_user_by_id(recipe.author_id)
        
        recipe_responses.append(RecipeResponse(
            id=recipe.id,
            title=recipe.title,
            description=recipe.description,
            ingredients=json.loads(recipe.ingredients),
            instructions=json.loads(recipe.instructions),
            prep_time=recipe.prep_time,
            cook_time=recipe.cook_time,
            servings=recipe.servings,
            difficulty=recipe.difficulty,
            cuisine=recipe.cuisine,
            category=recipe.category,
            image_url=recipe.image_url,
            author_id=recipe.author_id,
            author_name=author.name if author else "Unknown",
            average_rating=recipe.average_rating,
            rating_count=recipe.rating_count,
            is_active=recipe.is_active,
            created_at=recipe.created_at,
            updated_at=recipe.updated_at
        ))
    
    return PaginatedResponse(
        data=recipe_responses,
        total=total,
        page=page,
        size=size,
        pages=ceil(total / size) if total > 0 else 0
    )


@router.get(
    "/search",
    response_model=PaginatedResponse[RecipeResponse],
    summary="Search recipes",
    description="Search recipes with filters"
)
async def search_recipes(
    query: str | None = Query(None, description="Search query"),
    cuisine: str | None = Query(None, description="Filter by cuisine"),
    category: str | None = Query(None, description="Filter by category"),
    difficulty: str | None = Query(None, description="Filter by difficulty"),
    min_rating: float | None = Query(None, ge=0, le=5, description="Minimum rating"),
    author_id: str | None = Query(None, description="Filter by author"),
    page: int = Query(1, ge=1, description="Page number"),
    size: int = Query(settings.DEFAULT_PAGE_SIZE, ge=1, le=settings.MAX_PAGE_SIZE, description="Page size"),
    db: AsyncSession = Depends(get_db)
) -> PaginatedResponse[RecipeResponse]:
    """Search recipes."""
    search_params = RecipeSearchParams(
        query=query,
        cuisine=cuisine,
        category=category,
        difficulty=difficulty,
        min_rating=min_rating,
        author_id=author_id
    )
    
    recipe_service = RecipeService(db)
    skip = (page - 1) * size
    recipes, total = await recipe_service.search_recipes(search_params, skip=skip, limit=size)
    
    recipe_responses = []
    for recipe in recipes:
        # Get author name
        from app.services.user_service import UserService
        user_service = UserService(db)
        author = await user_service.get_user_by_id(recipe.author_id)
        
        recipe_responses.append(RecipeResponse(
            id=recipe.id,
            title=recipe.title,
            description=recipe.description,
            ingredients=json.loads(recipe.ingredients),
            instructions=json.loads(recipe.instructions),
            prep_time=recipe.prep_time,
            cook_time=recipe.cook_time,
            servings=recipe.servings,
            difficulty=recipe.difficulty,
            cuisine=recipe.cuisine,
            category=recipe.category,
            image_url=recipe.image_url,
            author_id=recipe.author_id,
            author_name=author.name if author else "Unknown",
            average_rating=recipe.average_rating,
            rating_count=recipe.rating_count,
            is_active=recipe.is_active,
            created_at=recipe.created_at,
            updated_at=recipe.updated_at
        ))
    
    return PaginatedResponse(
        data=recipe_responses,
        total=total,
        page=page,
        size=size,
        pages=ceil(total / size) if total > 0 else 0
    )


@router.get(
    "/{recipe_id}",
    response_model=RecipeResponse,
    summary="Get recipe by ID",
    description="Get a specific recipe by ID"
)
async def get_recipe(
    recipe_id: str,
    db: AsyncSession = Depends(get_db)
) -> RecipeResponse:
    """Get recipe by ID."""
    recipe_service = RecipeService(db)
    recipe = await recipe_service.get_recipe_by_id(recipe_id)
    
    if not recipe:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Recipe not found"
        )
    
    # Get author name
    from app.services.user_service import UserService
    user_service = UserService(db)
    author = await user_service.get_user_by_id(recipe.author_id)
    
    return RecipeResponse(
        id=recipe.id,
        title=recipe.title,
        description=recipe.description,
        ingredients=json.loads(recipe.ingredients),
        instructions=json.loads(recipe.instructions),
        prep_time=recipe.prep_time,
        cook_time=recipe.cook_time,
        servings=recipe.servings,
        difficulty=recipe.difficulty,
        cuisine=recipe.cuisine,
        category=recipe.category,
        image_url=recipe.image_url,
        author_id=recipe.author_id,
        author_name=author.name if author else "Unknown",
        average_rating=recipe.average_rating,
        rating_count=recipe.rating_count,
        is_active=recipe.is_active,
        created_at=recipe.created_at,
        updated_at=recipe.updated_at
    )


@router.put(
    "/{recipe_id}",
    response_model=RecipeResponse,
    summary="Update recipe",
    description="Update recipe information"
)
async def update_recipe(
    recipe_id: str,
    recipe_data: RecipeUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
) -> RecipeResponse:
    """Update recipe."""
    recipe_service = RecipeService(db)
    recipe = await recipe_service.update_recipe(recipe_id, recipe_data, current_user.id)
    
    return RecipeResponse(
        id=recipe.id,
        title=recipe.title,
        description=recipe.description,
        ingredients=json.loads(recipe.ingredients),
        instructions=json.loads(recipe.instructions),
        prep_time=recipe.prep_time,
        cook_time=recipe.cook_time,
        servings=recipe.servings,
        difficulty=recipe.difficulty,
        cuisine=recipe.cuisine,
        category=recipe.category,
        image_url=recipe.image_url,
        author_id=recipe.author_id,
        author_name=current_user.name,
        average_rating=recipe.average_rating,
        rating_count=recipe.rating_count,
        is_active=recipe.is_active,
        created_at=recipe.created_at,
        updated_at=recipe.updated_at
    )


@router.delete(
    "/{recipe_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete recipe",
    description="Delete a recipe (soft delete)"
)
async def delete_recipe(
    recipe_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Delete recipe."""
    recipe_service = RecipeService(db)
    await recipe_service.delete_recipe(recipe_id, current_user.id)
