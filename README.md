# Recipe Sharing Platform API

A comprehensive recipe sharing platform built with FastAPI, featuring user authentication, recipe management, search functionality, ratings, and comments.

## Features

- **User Authentication**: JWT-based authentication with secure password hashing
- **Recipe Management**: Create, read, update, and delete recipes
- **Advanced Search**: Search recipes by title, description, category, rating, and cooking time
- **Rating System**: Rate recipes from 1-5 stars with automatic average calculation
- **Comment System**: Comment on recipes and view all comments
- **Role-Based Access Control**: Admin, moderator, and user roles
- **RESTful API**: Well-structured REST API following best practices
- **Comprehensive Documentation**: Auto-generated OpenAPI/Swagger documentation
- **Database Migrations**: Alembic for database schema versioning
- **Testing**: Unit and integration tests with pytest
- **Docker Support**: Full containerization with Docker and Docker Compose

## Technology Stack

- **Framework**: FastAPI 0.104+
- **Database**: PostgreSQL with SQLAlchemy ORM (async)
- **Cache**: Redis
- **Authentication**: JWT with python-jose
- **Password Hashing**: bcrypt via passlib
- **Migrations**: Alembic
- **Testing**: pytest with async support
- **Validation**: Pydantic v2
- **ASGI Server**: Uvicorn

## Project Structure

```
app/
├── api/
│   ├── deps.py              # Shared dependencies
│   └── routes/
│       └── v1/
│           ├── auth.py      # Authentication endpoints
│           ├── users.py     # User management
│           ├── recipes.py   # Recipe management
│           ├── ratings.py   # Rating management
│           ├── comments.py  # Comment management
│           └── health.py    # Health checks
├── core/
│   ├── config.py           # Configuration
│   └── security.py         # Security utilities
├── db/
│   ├── base.py            # Database base
│   ├── session.py         # Database session
│   └── models/            # SQLAlchemy models
├── schemas/               # Pydantic schemas
└── main.py               # Application entry point
```

## Getting Started

### Prerequisites

- Python 3.11+
- PostgreSQL 15+
- Redis 7+
- Docker & Docker Compose (optional)

### Installation

#### Option 1: Local Development

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd recipe-sharing-platform
   ```

2. **Create virtual environment**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Set up environment variables**
   ```bash
   cp .env.example .env
   # Edit .env with your configuration
   ```

5. **Run database migrations**
   ```bash
   alembic upgrade head
   ```

6. **Start the application**
   ```bash
   uvicorn app.main:app --reload
   ```

#### Option 2: Docker

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd recipe-sharing-platform
   ```

2. **Start services with Docker Compose**
   ```bash
   docker-compose up -d
   ```

The API will be available at `http://localhost:8000`

## API Documentation

Once the application is running, visit:

- **Swagger UI**: http://localhost:8000/api/v1/docs
- **ReDoc**: http://localhost:8000/api/v1/redoc
- **OpenAPI JSON**: http://localhost:8000/api/v1/openapi.json

## API Endpoints

### Authentication
```
POST   /api/v1/auth/register      # Register new user
POST   /api/v1/auth/login          # Login user
```

### Users
```
GET    /api/v1/users/me            # Get current user profile
PUT    /api/v1/users/me            # Update current user profile
GET    /api/v1/users/{user_id}     # Get user by ID
GET    /api/v1/users               # List all users (admin only)
DELETE /api/v1/users/{user_id}     # Delete user (admin only)
```

### Recipes
```
POST   /api/v1/recipes/            # Create recipe
GET    /api/v1/recipes/            # List recipes
GET    /api/v1/recipes/search      # Search recipes
GET    /api/v1/recipes/{id}        # Get recipe
PUT    /api/v1/recipes/{id}        # Update recipe
DELETE /api/v1/recipes/{id}        # Delete recipe
GET    /api/v1/recipes/user/{id}   # Get user's recipes
```

### Ratings
```
POST   /api/v1/ratings/            # Create rating
PUT    /api/v1/ratings/{id}        # Update rating
DELETE /api/v1/ratings/{id}        # Delete rating
GET    /api/v1/ratings/recipe/{id} # Get recipe ratings
GET    /api/v1/ratings/user/me     # Get my ratings
```

### Comments
```
POST   /api/v1/comments/           # Create comment
PUT    /api/v1/comments/{id}       # Update comment
DELETE /api/v1/comments/{id}       # Delete comment
GET    /api/v1/comments/recipe/{id}# Get recipe comments
GET    /api/v1/comments/user/me    # Get my comments
```

### Health
```
GET    /api/v1/health/             # API health check
GET    /api/v1/health/db           # Database health check
```

## Database Migrations

### Create a new migration
```bash
alembic revision --autogenerate -m "Description of changes"
```

### Apply migrations
```bash
alembic upgrade head
```

### Rollback migration
```bash
alembic downgrade -1
```

### View migration history
```bash
alembic history
```

## Testing

### Run all tests
```bash
pytest
```

### Run with coverage
```bash
pytest --cov=app --cov-report=html
```

### Run specific test file
```bash
pytest tests/test_auth.py
```

### Run integration tests only
```bash
pytest -m integration
```

## Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| DATABASE_URL | PostgreSQL connection URL | Required |
| REDIS_URL | Redis connection URL | redis://localhost:6379/0 |
| SECRET_KEY | JWT secret key | Required |
| ALGORITHM | JWT algorithm | HS256 |
| ACCESS_TOKEN_EXPIRE_MINUTES | Token expiration time | 30 |
| ENV | Environment (development/production) | development |
| DEBUG | Debug mode | True |
| LOG_LEVEL | Logging level | INFO |
| ALLOWED_ORIGINS | CORS allowed origins | localhost |

## Security Features

- **JWT Authentication**: Secure token-based authentication
- **Password Hashing**: bcrypt for password storage
- **Input Validation**: Pydantic validation for all inputs
- **SQL Injection Protection**: SQLAlchemy ORM with parameterized queries
- **CORS Configuration**: Configurable CORS for frontend integration
- **Security Headers**: X-Content-Type-Options, X-Frame-Options, etc.
- **Role-Based Access Control**: Admin, moderator, and user roles

## Performance Optimizations

- **Async/Await**: Fully async application for better performance
- **Connection Pooling**: Database connection pooling
- **Redis Caching**: Ready for caching implementation
- **Database Indexing**: Optimized database queries with proper indexes
- **Pagination**: All list endpoints support pagination

## Development

### Code Style

This project follows PEP 8 guidelines. Format code with:
```bash
black app tests
```

### Type Checking

Run type checking with:
```bash
mypy app
```

### Linting

Run linter with:
```bash
flake8 app tests
```

## Production Deployment

### Environment Setup

1. Set strong SECRET_KEY
2. Set DEBUG=False
3. Configure proper DATABASE_URL
4. Set up SSL/TLS
5. Configure proper CORS origins
6. Set up monitoring and logging

### Docker Production Build

```bash
docker build -t recipe-api:latest .
docker run -p 8000:8000 --env-file .env recipe-api:latest
```

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests for new features
5. Ensure all tests pass
6. Submit a pull request

## License

This project is licensed under the MIT License.

## Support

For issues and questions, please open an issue on GitHub.

## API Usage Examples

### Register a User

```bash
curl -X POST "http://localhost:8000/api/v1/auth/register" \
  -H "Content-Type: application/json" \
  -d '{
    "email": "user@example.com",
    "name": "John Doe",
    "password": "SecurePassword123"
  }'
```

### Create a Recipe

```bash
curl -X POST "http://localhost:8000/api/v1/recipes/" \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -d '{
    "title": "Chocolate Cake",
    "description": "Delicious chocolate cake",
    "ingredients": "Flour, Sugar, Cocoa, Eggs, Butter",
    "instructions": "Mix ingredients and bake at 350F for 30 minutes",
    "prep_time": 20,
    "cook_time": 30,
    "servings": 8,
    "category": "dessert"
  }'
```

### Search Recipes

```bash
curl "http://localhost:8000/api/v1/recipes/search?query=chocolate&category=dessert&min_rating=4"
```

### Rate a Recipe

```bash
curl -X POST "http://localhost:8000/api/v1/ratings/" \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -d '{
    "recipe_id": "RECIPE_ID",
    "rating": 5
  }'
```
