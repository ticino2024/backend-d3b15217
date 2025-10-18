"""Tests for recipe endpoints."""
import pytest
from httpx import AsyncClient


@pytest.mark.integration
class TestRecipes:
    """Test recipe endpoints."""
    
    async def test_create_recipe(self, client: AsyncClient, auth_headers: dict):
        """Test recipe creation."""
        recipe_data = {
            "title": "Test Recipe",
            "description": "A delicious test recipe",
            "ingredients": "Ingredient 1, Ingredient 2",
            "instructions": "Step 1: Mix ingredients. Step 2: Cook.",
            "prep_time": 15,
            "cook_time": 30,
            "servings": 4,
            "category": "dinner"
        }
        
        response = await client.post(
            "/api/v1/recipes/",
            json=recipe_data,
            headers=auth_headers
        )
        
        assert response.status_code == 201
        data = response.json()
        assert data["title"] == "Test Recipe"
        assert data["category"] == "dinner"
        assert "id" in data
    
    async def test_create_recipe_unauthorized(self, client: AsyncClient):
        """Test creating recipe without authentication."""
        recipe_data = {
            "title": "Test Recipe",
            "description": "A delicious test recipe",
            "ingredients": "Ingredient 1, Ingredient 2",
            "instructions": "Step 1: Mix ingredients.",
            "prep_time": 15,
            "cook_time": 30,
            "servings": 4,
            "category": "dinner"
        }
        
        response = await client.post("/api/v1/recipes/", json=recipe_data)
        
        assert response.status_code == 403
    
    async def test_list_recipes(self, client: AsyncClient, auth_headers: dict):
        """Test listing recipes."""
        # Create a recipe first
        recipe_data = {
            "title": "Test Recipe",
            "description": "A delicious test recipe",
            "ingredients": "Ingredient 1",
            "instructions": "Step 1",
            "prep_time": 15,
            "cook_time": 30,
            "servings": 4,
            "category": "dinner"
        }
        await client.post("/api/v1/recipes/", json=recipe_data, headers=auth_headers)
        
        # List recipes
        response = await client.get("/api/v1/recipes/")
        
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)
        assert len(data) > 0
    
    async def test_get_recipe(self, client: AsyncClient, auth_headers: dict):
        """Test getting a recipe by ID."""
        # Create a recipe
        recipe_data = {
            "title": "Test Recipe",
            "description": "A delicious test recipe",
            "ingredients": "Ingredient 1",
            "instructions": "Step 1",
            "prep_time": 15,
            "cook_time": 30,
            "servings": 4,
            "category": "dinner"
        }
        create_response = await client.post(
            "/api/v1/recipes/",
            json=recipe_data,
            headers=auth_headers
        )
        recipe_id = create_response.json()["id"]
        
        # Get the recipe
        response = await client.get(f"/api/v1/recipes/{recipe_id}")
        
        assert response.status_code == 200
        data = response.json()
        assert data["id"] == recipe_id
        assert data["title"] == "Test Recipe"
    
    async def test_search_recipes(self, client: AsyncClient, auth_headers: dict):
        """Test searching recipes."""
        # Create recipes
        recipes = [
            {
                "title": "Pasta Recipe",
                "description": "Italian pasta dish",
                "ingredients": "Pasta, Sauce",
                "instructions": "Cook pasta",
                "prep_time": 10,
                "cook_time": 20,
                "servings": 2,
                "category": "dinner"
            },
            {
                "title": "Salad Recipe",
                "description": "Fresh salad",
                "ingredients": "Lettuce, Tomato",
                "instructions": "Mix vegetables",
                "prep_time": 5,
                "cook_time": 0,
                "servings": 1,
                "category": "lunch"
            }
        ]
        
        for recipe in recipes:
            await client.post("/api/v1/recipes/", json=recipe, headers=auth_headers)
        
        # Search for pasta
        response = await client.get("/api/v1/recipes/search?query=pasta")
        
        assert response.status_code == 200
        data = response.json()
        assert len(data) > 0
        assert any("Pasta" in recipe["title"] for recipe in data)
    
    async def test_update_recipe(self, client: AsyncClient, auth_headers: dict):
        """Test updating a recipe."""
        # Create a recipe
        recipe_data = {
            "title": "Original Title",
            "description": "Original description",
            "ingredients": "Ingredient 1",
            "instructions": "Step 1",
            "prep_time": 15,
            "cook_time": 30,
            "servings": 4,
            "category": "dinner"
        }
        create_response = await client.post(
            "/api/v1/recipes/",
            json=recipe_data,
            headers=auth_headers
        )
        recipe_id = create_response.json()["id"]
        
        # Update the recipe
        update_data = {"title": "Updated Title"}
        response = await client.put(
            f"/api/v1/recipes/{recipe_id}",
            json=update_data,
            headers=auth_headers
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["title"] == "Updated Title"
    
    async def test_delete_recipe(self, client: AsyncClient, auth_headers: dict):
        """Test deleting a recipe."""
        # Create a recipe
        recipe_data = {
            "title": "To Delete",
            "description": "Will be deleted",
            "ingredients": "Ingredient 1",
            "instructions": "Step 1",
            "prep_time": 15,
            "cook_time": 30,
            "servings": 4,
            "category": "dinner"
        }
        create_response = await client.post(
            "/api/v1/recipes/",
            json=recipe_data,
            headers=auth_headers
        )
        recipe_id = create_response.json()["id"]
        
        # Delete the recipe
        response = await client.delete(
            f"/api/v1/recipes/{recipe_id}",
            headers=auth_headers
        )
        
        assert response.status_code == 204
        
        # Try to get deleted recipe
        get_response = await client.get(f"/api/v1/recipes/{recipe_id}")
        assert get_response.status_code == 404
