# API Usage Examples

This document provides practical examples of using the Recipe Sharing Platform API.

## Table of Contents
- [Authentication](#authentication)
- [User Management](#user-management)
- [Recipe Management](#recipe-management)
- [Ratings](#ratings)
- [Search](#search)

## Base URL

```
http://localhost:8000/api/v1
```

## Authentication

### Register a New User

```bash
curl -X POST "http://localhost:8000/api/v1/auth/register" \
  -H "Content-Type: application/json" \
  -d '{
    "email": "john.doe@example.com",
    "name": "John Doe",
    "password": "SecurePass123"
  }'
```

Response:
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "refresh_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer",
  "user": {
    "id": "123e4567-e89b-12d3-a456-426614174000",
    "email": "john.doe@example.com",
    "name": "John Doe",
    "role": "user",
    "email_verified": false,
    "is_active": true,
    "created_at": "2024-10-19T10:30:00Z",
    "updated_at": null,
    "last_login": null
  }
}
```

### Login

```bash
curl -X POST "http://localhost:8000/api/v1/auth/login" \
  -H "Content-Type: application/json" \
  -d '{
    "email": "john.doe@example.com",
    "password": "SecurePass123"
  }'
```

## User Management

### Get Current User Profile

```bash
curl -X GET "http://localhost:8000/api/v1/users/profile/me" \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"
```

Response:
```json
{
  "id": "123e4567-e89b-12d3-a456-426614174000",
  "email": "john.doe@example.com",
  "name": "John Doe",
  "role": "user",
  "recipe_count": 5,
  "rating_count": 12,
  "created_at": "2024-10-19T10:30:00Z"
}
```

### Update User Profile

```bash
curl -X PUT "http://localhost:8000/api/v1/users/123e4567-e89b-12d3-a456-426614174000" \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "John Smith"
  }'
```

### List All Users (Admin Only)

```bash
curl -X GET "http://localhost:8000/api/v1/users?page=1&size=10" \
  -H "Authorization: Bearer ADMIN_ACCESS_TOKEN"
```

## Recipe Management

### Create a Recipe

```bash
curl -X POST "http://localhost:8000/api/v1/recipes" \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "title": "Classic Spaghetti Carbonara",
    "description": "A traditional Italian pasta dish with eggs, cheese, and bacon",
    "ingredients": [
      "400g spaghetti",
      "200g pancetta or bacon",
      "4 large eggs",
      "100g Parmesan cheese, grated",
      "Black pepper to taste",
      "Salt for pasta water"
    ],
    "instructions": [
      "Bring a large pot of salted water to boil",
      "Cook spaghetti according to package directions",
      "Meanwhile, cook pancetta in a large skillet until crispy",
      "Beat eggs with grated Parmesan in a bowl",
      "Drain pasta, reserving 1 cup pasta water",
      "Add hot pasta to skillet with pancetta",
      "Remove from heat and quickly stir in egg mixture",
      "Add pasta water if needed to create a creamy sauce",
      "Season with black pepper and serve immediately"
    ],
    "prep_time": 10,
    "cook_time": 15,
    "servings": 4,
    "difficulty": "medium",
    "cuisine": "Italian",
    "category": "dinner",
    "image_url": "https://example.com/carbonara.jpg"
  }'
```

Response:
```json
{
  "id": "456e4567-e89b-12d3-a456-426614174001",
  "title": "Classic Spaghetti Carbonara",
  "description": "A traditional Italian pasta dish with eggs, cheese, and bacon",
  "ingredients": ["400g spaghetti", "200g pancetta or bacon", ...],
  "instructions": ["Bring a large pot of salted water to boil", ...],
  "prep_time": 10,
  "cook_time": 15,
  "servings": 4,
  "difficulty": "medium",
  "cuisine": "Italian",
  "category": "dinner",
  "image_url": "https://example.com/carbonara.jpg",
  "author_id": "123e4567-e89b-12d3-a456-426614174000",
  "author_name": "John Doe",
  "average_rating": 0.0,
  "rating_count": 0,
  "is_active": true,
  "created_at": "2024-10-19T11:00:00Z",
  "updated_at": null
}
```

### Get Recipe by ID

```bash
curl -X GET "http://localhost:8000/api/v1/recipes/456e4567-e89b-12d3-a456-426614174001"
```

### List All Recipes

```bash
curl -X GET "http://localhost:8000/api/v1/recipes?page=1&size=10"
```

Response:
```json
{
  "data": [
    {
      "id": "456e4567-e89b-12d3-a456-426614174001",
      "title": "Classic Spaghetti Carbonara",
      ...
    }
  ],
  "total": 1,
  "page": 1,
  "size": 10,
  "pages": 1
}
```

### Update Recipe

```bash
curl -X PUT "http://localhost:8000/api/v1/recipes/456e4567-e89b-12d3-a456-426614174001" \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "title": "Authentic Spaghetti Carbonara",
    "prep_time": 15
  }'
```

### Delete Recipe

```bash
curl -X DELETE "http://localhost:8000/api/v1/recipes/456e4567-e89b-12d3-a456-426614174001" \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"
```

## Ratings

### Create a Rating

```bash
curl -X POST "http://localhost:8000/api/v1/ratings/recipes/456e4567-e89b-12d3-a456-426614174001" \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "rating": 5,
    "comment": "Absolutely delicious! Best carbonara I have ever made."
  }'
```

Response:
```json
{
  "id": "789e4567-e89b-12d3-a456-426614174002",
  "rating": 5,
  "comment": "Absolutely delicious! Best carbonara I have ever made.",
  "user_id": "123e4567-e89b-12d3-a456-426614174000",
  "user_name": "John Doe",
  "recipe_id": "456e4567-e89b-12d3-a456-426614174001",
  "created_at": "2024-10-19T12:00:00Z",
  "updated_at": null
}
```

### Get Recipe Ratings

```bash
curl -X GET "http://localhost:8000/api/v1/ratings/recipes/456e4567-e89b-12d3-a456-426614174001?page=1&size=10"
```

### Get My Ratings

```bash
curl -X GET "http://localhost:8000/api/v1/ratings/users/me?page=1&size=10" \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"
```

### Update Rating

```bash
curl -X PUT "http://localhost:8000/api/v1/ratings/789e4567-e89b-12d3-a456-426614174002" \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "rating": 4,
    "comment": "Great recipe, but I prefer less bacon"
  }'
```

### Delete Rating

```bash
curl -X DELETE "http://localhost:8000/api/v1/ratings/789e4567-e89b-12d3-a456-426614174002" \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"
```

## Search

### Search Recipes by Query

```bash
curl -X GET "http://localhost:8000/api/v1/recipes/search?query=pasta&page=1&size=10"
```

### Search by Cuisine

```bash
curl -X GET "http://localhost:8000/api/v1/recipes/search?cuisine=Italian&page=1&size=10"
```

### Search by Category

```bash
curl -X GET "http://localhost:8000/api/v1/recipes/search?category=dinner&page=1&size=10"
```

### Search by Difficulty

```bash
curl -X GET "http://localhost:8000/api/v1/recipes/search?difficulty=easy&page=1&size=10"
```

### Search by Minimum Rating

```bash
curl -X GET "http://localhost:8000/api/v1/recipes/search?min_rating=4.0&page=1&size=10"
```

### Search by Author

```bash
curl -X GET "http://localhost:8000/api/v1/recipes/search?author_id=123e4567-e89b-12d3-a456-426614174000&page=1&size=10"
```

### Combined Search

```bash
curl -X GET "http://localhost:8000/api/v1/recipes/search?query=pasta&cuisine=Italian&difficulty=medium&min_rating=4.0&page=1&size=10"
```

## Health Check

```bash
curl -X GET "http://localhost:8000/api/v1/health"
```

Response:
```json
{
  "status": "healthy",
  "version": "1.0.0"
}
```

## Python Examples

### Using requests library

```python
import requests

BASE_URL = "http://localhost:8000/api/v1"

# Register
response = requests.post(
    f"{BASE_URL}/auth/register",
    json={
        "email": "test@example.com",
        "name": "Test User",
        "password": "TestPass123"
    }
)
data = response.json()
access_token = data["access_token"]

# Create a recipe
headers = {"Authorization": f"Bearer {access_token}"}
response = requests.post(
    f"{BASE_URL}/recipes",
    headers=headers,
    json={
        "title": "Test Recipe",
        "description": "A test recipe",
        "ingredients": ["ingredient 1", "ingredient 2"],
        "instructions": ["step 1", "step 2"],
        "prep_time": 10,
        "cook_time": 20,
        "servings": 4,
        "difficulty": "easy",
        "cuisine": "Test",
        "category": "dinner"
    }
)
recipe = response.json()
print(f"Created recipe: {recipe['id']}")

# Search recipes
response = requests.get(
    f"{BASE_URL}/recipes/search",
    params={"query": "test", "cuisine": "Test"}
)
results = response.json()
print(f"Found {results['total']} recipes")
```

## Error Responses

### 400 Bad Request

```json
{
  "detail": "Invalid input data"
}
```

### 401 Unauthorized

```json
{
  "detail": "Invalid authentication credentials"
}
```

### 403 Forbidden

```json
{
  "detail": "Insufficient permissions"
}
```

### 404 Not Found

```json
{
  "detail": "Recipe not found"
}
```

### 409 Conflict

```json
{
  "detail": "User with this email already exists"
}
```

### 422 Validation Error

```json
{
  "detail": [
    {
      "loc": ["body", "password"],
      "msg": "Password must contain at least one uppercase letter",
      "type": "value_error"
    }
  ]
}
```

## Rate Limiting

The API implements rate limiting to prevent abuse. If you exceed the rate limit, you'll receive a 429 status code:

```json
{
  "detail": "Rate limit exceeded"
}
```

## Pagination

All list endpoints support pagination with the following query parameters:

- `page`: Page number (default: 1)
- `size`: Number of items per page (default: 10, max: 100)

Response includes pagination metadata:
```json
{
  "data": [...],
  "total": 100,
  "page": 1,
  "size": 10,
  "pages": 10
}
```
