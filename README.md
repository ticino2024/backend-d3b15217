# Recipe Sharing Platform API

A comprehensive FastAPI backend application for a recipe sharing platform with authentication, search functionality, and ratings.

## Features

- 🔐 **JWT Authentication**: Secure user authentication with access and refresh tokens
- 👤 **User Management**: User registration, login, profile management with role-based access control
- 📝 **Recipe Management**: Full CRUD operations for recipes with detailed information
- 🔍 **Advanced Search**: Search recipes by title, cuisine, category, difficulty, and ratings
- ⭐ **Rating System**: Users can rate and review recipes
- 🗄️ **PostgreSQL Database**: Robust data storage with SQLAlchemy ORM
- 🚀 **Redis Caching**: Fast data access with Redis
- 📚 **API Documentation**: Auto-generated OpenAPI/Swagger documentation
- 🐳 **Docker Support**: Containerized deployment with Docker Compose
- ✅ **Comprehensive Tests**: Full test coverage with pytest
- 🔄 **Database Migrations**: Alembic for database schema versioning

## Technology Stack

- **Framework**: FastAPI 0.104.1
- **Database**: PostgreSQL with SQLAlchemy (async)
- **Cache**: Redis
- **Authentication**: JWT with passlib (bcrypt)
- **Validation**: Pydantic v2
- **Migrations**: Alembic
- **Testing**: pytest with pytest-asyncio
- **Containerization**: Docker & Docker Compose

## Project Structure

```
.
├── app/
│   ├── api/                    # API routes and dependencies
│   │   ├── deps.py            # Shared dependencies
│   │   └── routes/
│   │       └── v1/            # API version 1
│   │           ├── auth.py    # Authentication endpoints
│   │           ├── users.py   # User management endpoints
│   │           ├── recipes.py # Recipe endpoints
│   │           ├── ratings.py # Rating endpoints
│   │           └── health.py  # Health check
│   ├── core/                  # Core configuration
│   │   ├── config.py         # Settings management
│   │   └── security.py       # Security utilities
│   ├── db/                    # Database
│   │   ├── base.py           # Base model
│   │   ├── session.py        # Database session
│   │   └── models/           # SQLAlchemy models
│   ├── schemas/               # Pydantic schemas
│   │   ├── common.py         # Common schemas
│   │   ├── user.py           # User schemas
│   │   ├── recipe.py         # Recipe schemas
│   │   └── rating.py         # Rating schemas
│   ├── services/              # Business logic
│   │   ├── user_service.py
│   │   ├── recipe_service.py
│   │   └── rating_service.py
│   └── main.py               # Application entry point
├── alembic/                   # Database migrations
├── tests/                     # Test suite
├── requirements.txt           # Python dependencies
├── Dockerfile                 # Docker configuration
├── docker-compose.yml         # Docker Compose configuration
└── README.md                  # This file
```

## Getting Started

### Prerequisites

- Python 3.11+
- PostgreSQL 15+
- Redis 7+
- Docker & Docker Compose (optional)

### Installation

#### Option 1: Docker Compose (Recommended)

1. Clone the repository:
```bash
git clone <repository-url>
cd workspace
```

2. Create environment file:
```bash
cp .env.example .env
# Edit .env with your configuration
```

3. Start services:
```bash
docker-compose up -d
```

4. The API will be available at `http://localhost:8000`

#### Option 2: Manual Installation

1. Clone the repository:
```bash
git clone <repository-url>
cd workspace
```

2. Create virtual environment:
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

4. Set up environment variables:
```bash
cp .env.example .env
# Edit .env with your configuration
```

5. Run database migrations:
```bash
alembic upgrade head
```

6. Start the application:
```bash
uvicorn app.main:app --reload
```

The API will be available at `http://localhost:8000`

## API Documentation

Once the application is running, you can access:

- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc
- **OpenAPI JSON**: http://localhost:8000/openapi.json

## API Endpoints

### Authentication
- `POST /api/v1/auth/register` - Register a new user
- `POST /api/v1/auth/login` - Login and get tokens

### Users
- `GET /api/v1/users` - List users (admin only)
- `GET /api/v1/users/{user_id}` - Get user by ID
- `PUT /api/v1/users/{user_id}` - Update user
- `DELETE /api/v1/users/{user_id}` - Delete user (admin only)
- `GET /api/v1/users/profile/me` - Get current user profile

### Recipes
- `POST /api/v1/recipes` - Create a recipe
- `GET /api/v1/recipes` - List all recipes
- `GET /api/v1/recipes/search` - Search recipes with filters
- `GET /api/v1/recipes/{recipe_id}` - Get recipe by ID
- `PUT /api/v1/recipes/{recipe_id}` - Update recipe
- `DELETE /api/v1/recipes/{recipe_id}` - Delete recipe

### Ratings
- `POST /api/v1/ratings/recipes/{recipe_id}` - Create a rating
- `GET /api/v1/ratings/recipes/{recipe_id}` - Get recipe ratings
- `GET /api/v1/ratings/users/me` - Get my ratings
- `PUT /api/v1/ratings/{rating_id}` - Update rating
- `DELETE /api/v1/ratings/{rating_id}` - Delete rating

### Health
- `GET /api/v1/health` - Health check endpoint

## Testing

Run the test suite:

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=app

# Run specific test file
pytest tests/test_recipes.py

# Run with verbose output
pytest -v
```

## Database Migrations

Create a new migration:
```bash
alembic revision --autogenerate -m "Description of changes"
```

Apply migrations:
```bash
alembic upgrade head
```

Rollback migration:
```bash
alembic downgrade -1
```

## Environment Variables

Key environment variables (see `.env.example` for complete list):

- `DATABASE_URL` - PostgreSQL connection string
- `REDIS_URL` - Redis connection string
- `SECRET_KEY` - JWT secret key (change in production!)
- `ALGORITHM` - JWT algorithm (default: HS256)
- `ACCESS_TOKEN_EXPIRE_MINUTES` - Token expiration (default: 30)
- `ALLOWED_ORIGINS` - CORS allowed origins
- `ENV` - Environment (development/production)
- `DEBUG` - Debug mode (True/False)

## Security Features

- JWT-based authentication with access and refresh tokens
- Password hashing with bcrypt
- Role-based access control (RBAC)
- Input validation with Pydantic
- SQL injection prevention with SQLAlchemy ORM
- CORS configuration
- Security headers (X-Content-Type-Options, X-Frame-Options, etc.)
- Soft deletes for data retention

## Production Deployment

### Docker Deployment

1. Build production image:
```bash
docker build -t recipe-api:latest .
```

2. Run with docker-compose:
```bash
docker-compose -f docker-compose.yml up -d
```

### Environment Configuration

For production:
1. Set `ENV=production`
2. Set `DEBUG=False`
3. Use a strong `SECRET_KEY`
4. Configure proper `ALLOWED_ORIGINS`
5. Use production-grade PostgreSQL and Redis instances
6. Set up SSL/TLS
7. Configure proper logging
8. Set up monitoring and alerting

## Performance Considerations

- Database connection pooling configured
- Async database operations for better concurrency
- Indexed database fields for faster queries
- Redis caching for frequently accessed data
- Pagination for large result sets
- Efficient query optimization with SQLAlchemy

## Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## License

This project is licensed under the MIT License.

## Support

For issues and questions:
- Create an issue in the repository
- Check the API documentation at `/docs`
- Review the test files for usage examples

## Acknowledgments

- FastAPI for the amazing framework
- SQLAlchemy for powerful ORM capabilities
- Pydantic for data validation
- The Python community for excellent libraries
