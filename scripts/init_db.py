"""Initialize database with sample data."""
import asyncio
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker

from app.core.config import settings
from app.core.security import get_password_hash
from app.db.base import Base
from app.db.models.user import User, UserRole
from app.db.models.recipe import Recipe, RecipeCategory


async def init_db():
    """Initialize database with sample data."""
    engine = create_async_engine(settings.DATABASE_URL, echo=True)
    
    # Create all tables
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    
    # Create session
    async_session = sessionmaker(
        engine, class_=AsyncSession, expire_on_commit=False
    )
    
    async with async_session() as session:
        # Create admin user
        admin = User(
            email="admin@example.com",
            name="Admin User",
            password_hash=get_password_hash("AdminPassword123"),
            role=UserRole.ADMIN
        )
        session.add(admin)
        
        # Create regular user
        user = User(
            email="user@example.com",
            name="Regular User",
            password_hash=get_password_hash("UserPassword123"),
            role=UserRole.USER
        )
        session.add(user)
        
        await session.commit()
        await session.refresh(user)
        
        # Create sample recipes
        recipes = [
            Recipe(
                title="Classic Spaghetti Carbonara",
                description="Traditional Italian pasta dish with eggs, cheese, and bacon",
                ingredients="Spaghetti, Eggs, Parmesan cheese, Bacon, Black pepper, Salt",
                instructions="1. Cook spaghetti. 2. Fry bacon. 3. Mix eggs and cheese. 4. Combine all ingredients.",
                prep_time=10,
                cook_time=20,
                servings=4,
                category=RecipeCategory.DINNER,
                author_id=user.id,
                average_rating=4.5,
                rating_count=10
            ),
            Recipe(
                title="Greek Salad",
                description="Fresh Mediterranean salad with feta cheese",
                ingredients="Tomatoes, Cucumbers, Red onion, Feta cheese, Olives, Olive oil, Lemon",
                instructions="1. Chop vegetables. 2. Add feta and olives. 3. Dress with olive oil and lemon.",
                prep_time=15,
                cook_time=0,
                servings=2,
                category=RecipeCategory.LUNCH,
                author_id=user.id,
                average_rating=4.8,
                rating_count=15
            ),
            Recipe(
                title="Chocolate Chip Cookies",
                description="Classic American cookies with chocolate chips",
                ingredients="Flour, Butter, Sugar, Eggs, Chocolate chips, Vanilla extract, Baking soda",
                instructions="1. Mix dry ingredients. 2. Cream butter and sugar. 3. Combine and add chips. 4. Bake at 350F for 12 minutes.",
                prep_time=15,
                cook_time=12,
                servings=24,
                category=RecipeCategory.DESSERT,
                author_id=user.id,
                average_rating=5.0,
                rating_count=25
            )
        ]
        
        for recipe in recipes:
            session.add(recipe)
        
        await session.commit()
    
    await engine.dispose()
    print("Database initialized with sample data!")


if __name__ == "__main__":
    asyncio.run(init_db())
