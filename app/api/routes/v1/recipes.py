"""Recipe management endpoints."""
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, or_, func
from typing import List, Optional

from app.db.session import get_db
from app.db.models.user import User
from app.db.models.recipe import Recipe, RecipeCategory
from app.schemas.recipe import RecipeCreate, RecipeUpdate, RecipeResponse, RecipeSearchParams
from app.api.deps import get_current_user


router = APIRouter()


@router.post(
    "/",
    response_model=RecipeResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create a new recipe",
    description="Create a new recipe"
)
async def create_recipe(
    recipe_data: RecipeCreate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
) -> RecipeResponse:
    """Create a new recipe."""
    new_recipe = Recipe(
        **recipe_data.model_dump(),
        author_id=current_user.id
    )
    
    db.add(new_recipe)
    await db.commit()
    await db.refresh(new_recipe)
    
    return RecipeResponse.model_validate(new_recipe)


@router.get(
    "/",
    response_model=List[RecipeResponse],
    summary="List recipes",
    description="List all recipes with optional pagination"
)
async def list_recipes(
    skip: int = Query(0, ge=0),
    limit: int = Query(10, ge=1, le=100),
    db: AsyncSession = Depends(get_db)
) -> List[RecipeResponse]:
    """List all recipes."""
    result = await db.execute(
        select(Recipe)
        .where(Recipe.is_active == True)
        .order_by(Recipe.created_at.desc())
        .offset(skip)
        .limit(limit)
    )
    recipes = result.scalars().all()
    
    return [RecipeResponse.model_validate(recipe) for recipe in recipes]


@router.get(
    "/search",
    response_model=List[RecipeResponse],
    summary="Search recipes",
    description="Search recipes by title, description, or filter by category and rating"
)
async def search_recipes(
    query: Optional[str] = Query(None, description="Search query"),
    category: Optional[RecipeCategory] = Query(None, description="Filter by category"),
    min_rating: Optional[float] = Query(None, ge=0, le=5, description="Minimum rating"),
    max_prep_time: Optional[int] = Query(None, ge=0, description="Maximum prep time"),
    max_cook_time: Optional[int] = Query(None, ge=0, description="Maximum cook time"),
    skip: int = Query(0, ge=0),
    limit: int = Query(10, ge=1, le=100),
    db: AsyncSession = Depends(get_db)
) -> List[RecipeResponse]:
    """Search recipes."""
    # Build query
    query_stmt = select(Recipe).where(Recipe.is_active == True)
    
    # Apply filters
    if query:
        search_pattern = f"%{query}%"
        query_stmt = query_stmt.where(
            or_(
                Recipe.title.ilike(search_pattern),
                Recipe.description.ilike(search_pattern),
                Recipe.ingredients.ilike(search_pattern)
            )
        )
    
    if category:
        query_stmt = query_stmt.where(Recipe.category == category)
    
    if min_rating is not None:
        query_stmt = query_stmt.where(Recipe.average_rating >= min_rating)
    
    if max_prep_time is not None:
        query_stmt = query_stmt.where(Recipe.prep_time <= max_prep_time)
    
    if max_cook_time is not None:
        query_stmt = query_stmt.where(Recipe.cook_time <= max_cook_time)
    
    # Apply pagination and ordering
    query_stmt = query_stmt.order_by(Recipe.average_rating.desc()).offset(skip).limit(limit)
    
    result = await db.execute(query_stmt)
    recipes = result.scalars().all()
    
    return [RecipeResponse.model_validate(recipe) for recipe in recipes]


@router.get(
    "/{recipe_id}",
    response_model=RecipeResponse,
    summary="Get recipe by ID",
    description="Get a recipe by its ID"
)
async def get_recipe(
    recipe_id: str,
    db: AsyncSession = Depends(get_db)
) -> RecipeResponse:
    """Get recipe by ID."""
    result = await db.execute(select(Recipe).where(Recipe.id == recipe_id))
    recipe = result.scalar_one_or_none()
    
    if not recipe or not recipe.is_active:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Recipe not found"
        )
    
    return RecipeResponse.model_validate(recipe)


@router.put(
    "/{recipe_id}",
    response_model=RecipeResponse,
    summary="Update recipe",
    description="Update a recipe (only the author can update)"
)
async def update_recipe(
    recipe_id: str,
    recipe_data: RecipeUpdate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
) -> RecipeResponse:
    """Update recipe."""
    result = await db.execute(select(Recipe).where(Recipe.id == recipe_id))
    recipe = result.scalar_one_or_none()
    
    if not recipe or not recipe.is_active:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Recipe not found"
        )
    
    # Check if user is the author
    if recipe.author_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only the author can update this recipe"
        )
    
    # Update fields
    update_data = recipe_data.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(recipe, field, value)
    
    await db.commit()
    await db.refresh(recipe)
    
    return RecipeResponse.model_validate(recipe)


@router.delete(
    "/{recipe_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete recipe",
    description="Soft delete a recipe (only the author can delete)"
)
async def delete_recipe(
    recipe_id: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Soft delete a recipe."""
    result = await db.execute(select(Recipe).where(Recipe.id == recipe_id))
    recipe = result.scalar_one_or_none()
    
    if not recipe or not recipe.is_active:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Recipe not found"
        )
    
    # Check if user is the author
    if recipe.author_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only the author can delete this recipe"
        )
    
    recipe.is_active = False
    await db.commit()


@router.get(
    "/user/{user_id}",
    response_model=List[RecipeResponse],
    summary="Get user recipes",
    description="Get all recipes created by a specific user"
)
async def get_user_recipes(
    user_id: str,
    skip: int = Query(0, ge=0),
    limit: int = Query(10, ge=1, le=100),
    db: AsyncSession = Depends(get_db)
) -> List[RecipeResponse]:
    """Get user recipes."""
    result = await db.execute(
        select(Recipe)
        .where(Recipe.author_id == user_id, Recipe.is_active == True)
        .order_by(Recipe.created_at.desc())
        .offset(skip)
        .limit(limit)
    )
    recipes = result.scalars().all()
    
    return [RecipeResponse.model_validate(recipe) for recipe in recipes]
