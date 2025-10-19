"""Recipe service for business logic."""

from typing import Optional, List
import json
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, update, or_
from fastapi import HTTPException, status

from app.db.models.recipe import Recipe
from app.db.models.user import User
from app.schemas.recipe import RecipeCreate, RecipeUpdate, RecipeSearchParams


class RecipeService:
    """Recipe service."""
    
    def __init__(self, db: AsyncSession):
        self.db = db
    
    async def create_recipe(self, recipe_data: RecipeCreate, author_id: str) -> Recipe:
        """Create a new recipe."""
        # Verify author exists
        result = await self.db.execute(
            select(User).where(User.id == author_id, User.is_active == True)
        )
        author = result.scalar_one_or_none()
        
        if not author:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Author not found"
            )
        
        # Create recipe
        recipe = Recipe(
            title=recipe_data.title,
            description=recipe_data.description,
            ingredients=json.dumps(recipe_data.ingredients),
            instructions=json.dumps(recipe_data.instructions),
            prep_time=recipe_data.prep_time,
            cook_time=recipe_data.cook_time,
            servings=recipe_data.servings,
            difficulty=recipe_data.difficulty,
            cuisine=recipe_data.cuisine,
            category=recipe_data.category,
            image_url=recipe_data.image_url,
            author_id=author_id,
        )
        
        self.db.add(recipe)
        await self.db.flush()
        await self.db.refresh(recipe)
        
        return recipe
    
    async def get_recipe_by_id(self, recipe_id: str) -> Optional[Recipe]:
        """Get recipe by ID."""
        result = await self.db.execute(
            select(Recipe).where(Recipe.id == recipe_id, Recipe.is_active == True)
        )
        return result.scalar_one_or_none()
    
    async def update_recipe(self, recipe_id: str, recipe_data: RecipeUpdate, user_id: str) -> Optional[Recipe]:
        """Update recipe."""
        recipe = await self.get_recipe_by_id(recipe_id)
        
        if not recipe:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Recipe not found"
            )
        
        # Check if user is the author
        if recipe.author_id != user_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Not authorized to update this recipe"
            )
        
        # Update fields
        update_data = recipe_data.model_dump(exclude_unset=True)
        
        # Convert lists to JSON strings
        if 'ingredients' in update_data:
            update_data['ingredients'] = json.dumps(update_data['ingredients'])
        if 'instructions' in update_data:
            update_data['instructions'] = json.dumps(update_data['instructions'])
        
        if update_data:
            await self.db.execute(
                update(Recipe)
                .where(Recipe.id == recipe_id)
                .values(**update_data)
            )
            await self.db.commit()
            await self.db.refresh(recipe)
        
        return recipe
    
    async def delete_recipe(self, recipe_id: str, user_id: str) -> bool:
        """Soft delete recipe."""
        recipe = await self.get_recipe_by_id(recipe_id)
        
        if not recipe:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Recipe not found"
            )
        
        # Check if user is the author
        if recipe.author_id != user_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Not authorized to delete this recipe"
            )
        
        await self.db.execute(
            update(Recipe)
            .where(Recipe.id == recipe_id)
            .values(is_active=False)
        )
        await self.db.commit()
        
        return True
    
    async def list_recipes(self, skip: int = 0, limit: int = 100) -> tuple[List[Recipe], int]:
        """List recipes with pagination."""
        # Get total count
        count_result = await self.db.execute(
            select(func.count(Recipe.id)).where(Recipe.is_active == True)
        )
        total = count_result.scalar() or 0
        
        # Get recipes
        result = await self.db.execute(
            select(Recipe)
            .where(Recipe.is_active == True)
            .offset(skip)
            .limit(limit)
            .order_by(Recipe.created_at.desc())
        )
        recipes = result.scalars().all()
        
        return list(recipes), total
    
    async def search_recipes(
        self,
        search_params: RecipeSearchParams,
        skip: int = 0,
        limit: int = 100
    ) -> tuple[List[Recipe], int]:
        """Search recipes with filters."""
        query = select(Recipe).where(Recipe.is_active == True)
        
        # Apply filters
        if search_params.query:
            search_term = f"%{search_params.query}%"
            query = query.where(
                or_(
                    Recipe.title.ilike(search_term),
                    Recipe.description.ilike(search_term)
                )
            )
        
        if search_params.cuisine:
            query = query.where(Recipe.cuisine == search_params.cuisine)
        
        if search_params.category:
            query = query.where(Recipe.category == search_params.category)
        
        if search_params.difficulty:
            query = query.where(Recipe.difficulty == search_params.difficulty)
        
        if search_params.min_rating is not None:
            query = query.where(Recipe.average_rating >= search_params.min_rating)
        
        if search_params.author_id:
            query = query.where(Recipe.author_id == search_params.author_id)
        
        # Get total count
        count_result = await self.db.execute(
            select(func.count()).select_from(query.subquery())
        )
        total = count_result.scalar() or 0
        
        # Get recipes
        query = query.offset(skip).limit(limit).order_by(Recipe.created_at.desc())
        result = await self.db.execute(query)
        recipes = result.scalars().all()
        
        return list(recipes), total
    
    async def update_recipe_ratings(self, recipe_id: str) -> None:
        """Update recipe average rating and count."""
        from app.db.models.rating import Rating
        
        # Calculate average rating
        result = await self.db.execute(
            select(
                func.avg(Rating.rating).label('avg_rating'),
                func.count(Rating.id).label('count')
            ).where(Rating.recipe_id == recipe_id)
        )
        row = result.first()
        
        avg_rating = float(row.avg_rating) if row.avg_rating else 0.0
        count = int(row.count) if row.count else 0
        
        # Update recipe
        await self.db.execute(
            update(Recipe)
            .where(Recipe.id == recipe_id)
            .values(average_rating=avg_rating, rating_count=count)
        )
        await self.db.commit()
