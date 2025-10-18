"""Tests for rating endpoints."""
import pytest
from httpx import AsyncClient


@pytest.mark.integration
class TestRatings:
    """Test rating endpoints."""
    
    async def test_create_rating(self, client: AsyncClient, auth_headers: dict):
        """Test creating a rating."""
        # Create a recipe first
        recipe_data = {
            "title": "Test Recipe",
            "description": "Test description",
            "ingredients": "Ingredients",
            "instructions": "Instructions",
            "prep_time": 10,
            "cook_time": 20,
            "servings": 2,
            "category": "dinner"
        }
        recipe_response = await client.post(
            "/api/v1/recipes/",
            json=recipe_data,
            headers=auth_headers
        )
        recipe_id = recipe_response.json()["id"]
        
        # Create rating
        rating_data = {
            "recipe_id": recipe_id,
            "rating": 5
        }
        response = await client.post(
            "/api/v1/ratings/",
            json=rating_data,
            headers=auth_headers
        )
        
        assert response.status_code == 201
        data = response.json()
        assert data["rating"] == 5
        assert data["recipe_id"] == recipe_id
    
    async def test_create_duplicate_rating(self, client: AsyncClient, auth_headers: dict):
        """Test creating duplicate rating for same recipe."""
        # Create a recipe
        recipe_data = {
            "title": "Test Recipe",
            "description": "Test description",
            "ingredients": "Ingredients",
            "instructions": "Instructions",
            "prep_time": 10,
            "cook_time": 20,
            "servings": 2,
            "category": "dinner"
        }
        recipe_response = await client.post(
            "/api/v1/recipes/",
            json=recipe_data,
            headers=auth_headers
        )
        recipe_id = recipe_response.json()["id"]
        
        # Create first rating
        rating_data = {"recipe_id": recipe_id, "rating": 5}
        await client.post("/api/v1/ratings/", json=rating_data, headers=auth_headers)
        
        # Try to create second rating
        response = await client.post(
            "/api/v1/ratings/",
            json=rating_data,
            headers=auth_headers
        )
        
        assert response.status_code == 409
    
    async def test_get_recipe_ratings(self, client: AsyncClient, auth_headers: dict):
        """Test getting ratings for a recipe."""
        # Create a recipe
        recipe_data = {
            "title": "Test Recipe",
            "description": "Test description",
            "ingredients": "Ingredients",
            "instructions": "Instructions",
            "prep_time": 10,
            "cook_time": 20,
            "servings": 2,
            "category": "dinner"
        }
        recipe_response = await client.post(
            "/api/v1/recipes/",
            json=recipe_data,
            headers=auth_headers
        )
        recipe_id = recipe_response.json()["id"]
        
        # Create rating
        rating_data = {"recipe_id": recipe_id, "rating": 4}
        await client.post("/api/v1/ratings/", json=rating_data, headers=auth_headers)
        
        # Get ratings
        response = await client.get(f"/api/v1/ratings/recipe/{recipe_id}")
        
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)
        assert len(data) > 0
