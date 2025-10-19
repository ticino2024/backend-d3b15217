"""Rating tests."""

import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_create_rating(client: AsyncClient, sample_recipe_data, auth_headers):
    """Test rating creation."""
    # Create a recipe
    recipe_response = await client.post(
        "/api/v1/recipes",
        json=sample_recipe_data,
        headers=auth_headers
    )
    recipe_id = recipe_response.json()["id"]
    
    # Create another user to rate the recipe
    other_user_data = {
        "email": "other@example.com",
        "name": "Other User",
        "password": "OtherPass123"
    }
    register_response = await client.post("/api/v1/auth/register", json=other_user_data)
    other_token = register_response.json()["access_token"]
    other_headers = {"Authorization": f"Bearer {other_token}"}
    
    # Create rating
    rating_data = {
        "rating": 5,
        "comment": "Excellent recipe!"
    }
    response = await client.post(
        f"/api/v1/ratings/recipes/{recipe_id}",
        json=rating_data,
        headers=other_headers
    )
    
    assert response.status_code == 201
    data = response.json()
    assert data["rating"] == rating_data["rating"]
    assert data["comment"] == rating_data["comment"]
    assert data["recipe_id"] == recipe_id


@pytest.mark.asyncio
async def test_create_duplicate_rating(client: AsyncClient, sample_recipe_data, auth_headers):
    """Test creating duplicate rating."""
    # Create a recipe
    recipe_response = await client.post(
        "/api/v1/recipes",
        json=sample_recipe_data,
        headers=auth_headers
    )
    recipe_id = recipe_response.json()["id"]
    
    # Create another user
    other_user_data = {
        "email": "other@example.com",
        "name": "Other User",
        "password": "OtherPass123"
    }
    register_response = await client.post("/api/v1/auth/register", json=other_user_data)
    other_token = register_response.json()["access_token"]
    other_headers = {"Authorization": f"Bearer {other_token}"}
    
    # Create first rating
    rating_data = {"rating": 5, "comment": "Great!"}
    await client.post(
        f"/api/v1/ratings/recipes/{recipe_id}",
        json=rating_data,
        headers=other_headers
    )
    
    # Try to create duplicate rating
    response = await client.post(
        f"/api/v1/ratings/recipes/{recipe_id}",
        json=rating_data,
        headers=other_headers
    )
    
    assert response.status_code == 409


@pytest.mark.asyncio
async def test_get_recipe_ratings(client: AsyncClient, sample_recipe_data, auth_headers):
    """Test getting recipe ratings."""
    # Create a recipe
    recipe_response = await client.post(
        "/api/v1/recipes",
        json=sample_recipe_data,
        headers=auth_headers
    )
    recipe_id = recipe_response.json()["id"]
    
    # Create another user and rating
    other_user_data = {
        "email": "other@example.com",
        "name": "Other User",
        "password": "OtherPass123"
    }
    register_response = await client.post("/api/v1/auth/register", json=other_user_data)
    other_token = register_response.json()["access_token"]
    other_headers = {"Authorization": f"Bearer {other_token}"}
    
    rating_data = {"rating": 4, "comment": "Good recipe"}
    await client.post(
        f"/api/v1/ratings/recipes/{recipe_id}",
        json=rating_data,
        headers=other_headers
    )
    
    # Get ratings
    response = await client.get(f"/api/v1/ratings/recipes/{recipe_id}")
    
    assert response.status_code == 200
    data = response.json()
    assert "data" in data
    assert len(data["data"]) > 0


@pytest.mark.asyncio
async def test_update_rating(client: AsyncClient, sample_recipe_data, auth_headers):
    """Test updating a rating."""
    # Create a recipe
    recipe_response = await client.post(
        "/api/v1/recipes",
        json=sample_recipe_data,
        headers=auth_headers
    )
    recipe_id = recipe_response.json()["id"]
    
    # Create another user and rating
    other_user_data = {
        "email": "other@example.com",
        "name": "Other User",
        "password": "OtherPass123"
    }
    register_response = await client.post("/api/v1/auth/register", json=other_user_data)
    other_token = register_response.json()["access_token"]
    other_headers = {"Authorization": f"Bearer {other_token}"}
    
    rating_data = {"rating": 3, "comment": "Average"}
    rating_response = await client.post(
        f"/api/v1/ratings/recipes/{recipe_id}",
        json=rating_data,
        headers=other_headers
    )
    rating_id = rating_response.json()["id"]
    
    # Update rating
    update_data = {"rating": 5, "comment": "Actually, it's excellent!"}
    response = await client.put(
        f"/api/v1/ratings/{rating_id}",
        json=update_data,
        headers=other_headers
    )
    
    assert response.status_code == 200
    data = response.json()
    assert data["rating"] == update_data["rating"]
    assert data["comment"] == update_data["comment"]


@pytest.mark.asyncio
async def test_delete_rating(client: AsyncClient, sample_recipe_data, auth_headers):
    """Test deleting a rating."""
    # Create a recipe
    recipe_response = await client.post(
        "/api/v1/recipes",
        json=sample_recipe_data,
        headers=auth_headers
    )
    recipe_id = recipe_response.json()["id"]
    
    # Create another user and rating
    other_user_data = {
        "email": "other@example.com",
        "name": "Other User",
        "password": "OtherPass123"
    }
    register_response = await client.post("/api/v1/auth/register", json=other_user_data)
    other_token = register_response.json()["access_token"]
    other_headers = {"Authorization": f"Bearer {other_token}"}
    
    rating_data = {"rating": 4}
    rating_response = await client.post(
        f"/api/v1/ratings/recipes/{recipe_id}",
        json=rating_data,
        headers=other_headers
    )
    rating_id = rating_response.json()["id"]
    
    # Delete rating
    response = await client.delete(
        f"/api/v1/ratings/{rating_id}",
        headers=other_headers
    )
    
    assert response.status_code == 204
