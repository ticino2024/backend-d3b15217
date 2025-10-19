"""Recipe tests."""

import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_create_recipe(client: AsyncClient, sample_recipe_data, auth_headers):
    """Test recipe creation."""
    response = await client.post(
        "/api/v1/recipes",
        json=sample_recipe_data,
        headers=auth_headers
    )
    
    assert response.status_code == 201
    data = response.json()
    assert data["title"] == sample_recipe_data["title"]
    assert data["description"] == sample_recipe_data["description"]
    assert data["difficulty"] == sample_recipe_data["difficulty"]
    assert "id" in data
    assert "author_id" in data


@pytest.mark.asyncio
async def test_create_recipe_unauthorized(client: AsyncClient, sample_recipe_data):
    """Test creating recipe without authentication."""
    response = await client.post("/api/v1/recipes", json=sample_recipe_data)
    assert response.status_code == 403


@pytest.mark.asyncio
async def test_list_recipes(client: AsyncClient, sample_recipe_data, auth_headers):
    """Test listing recipes."""
    # Create a recipe
    await client.post(
        "/api/v1/recipes",
        json=sample_recipe_data,
        headers=auth_headers
    )
    
    # List recipes
    response = await client.get("/api/v1/recipes")
    
    assert response.status_code == 200
    data = response.json()
    assert "data" in data
    assert "total" in data
    assert "page" in data
    assert len(data["data"]) > 0


@pytest.mark.asyncio
async def test_get_recipe(client: AsyncClient, sample_recipe_data, auth_headers):
    """Test getting a specific recipe."""
    # Create a recipe
    create_response = await client.post(
        "/api/v1/recipes",
        json=sample_recipe_data,
        headers=auth_headers
    )
    recipe_id = create_response.json()["id"]
    
    # Get recipe
    response = await client.get(f"/api/v1/recipes/{recipe_id}")
    
    assert response.status_code == 200
    data = response.json()
    assert data["id"] == recipe_id
    assert data["title"] == sample_recipe_data["title"]


@pytest.mark.asyncio
async def test_update_recipe(client: AsyncClient, sample_recipe_data, auth_headers):
    """Test updating a recipe."""
    # Create a recipe
    create_response = await client.post(
        "/api/v1/recipes",
        json=sample_recipe_data,
        headers=auth_headers
    )
    recipe_id = create_response.json()["id"]
    
    # Update recipe
    update_data = {"title": "Updated Recipe Title"}
    response = await client.put(
        f"/api/v1/recipes/{recipe_id}",
        json=update_data,
        headers=auth_headers
    )
    
    assert response.status_code == 200
    data = response.json()
    assert data["title"] == update_data["title"]


@pytest.mark.asyncio
async def test_delete_recipe(client: AsyncClient, sample_recipe_data, auth_headers):
    """Test deleting a recipe."""
    # Create a recipe
    create_response = await client.post(
        "/api/v1/recipes",
        json=sample_recipe_data,
        headers=auth_headers
    )
    recipe_id = create_response.json()["id"]
    
    # Delete recipe
    response = await client.delete(
        f"/api/v1/recipes/{recipe_id}",
        headers=auth_headers
    )
    
    assert response.status_code == 204


@pytest.mark.asyncio
async def test_search_recipes(client: AsyncClient, sample_recipe_data, auth_headers):
    """Test searching recipes."""
    # Create a recipe
    await client.post(
        "/api/v1/recipes",
        json=sample_recipe_data,
        headers=auth_headers
    )
    
    # Search recipes
    response = await client.get(
        "/api/v1/recipes/search",
        params={"query": "Test", "cuisine": "Italian"}
    )
    
    assert response.status_code == 200
    data = response.json()
    assert "data" in data
    assert len(data["data"]) > 0
