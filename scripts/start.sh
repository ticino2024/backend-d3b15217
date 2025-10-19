#!/bin/bash

# Recipe Sharing Platform API - Quick Start Script

set -e

echo "🚀 Starting Recipe Sharing Platform API..."

# Check if .env exists
if [ ! -f .env ]; then
    echo "📝 Creating .env file from .env.example..."
    cp .env.example .env
    echo "⚠️  Please edit .env file with your configuration"
fi

# Check if using Docker Compose
if command -v docker-compose &> /dev/null; then
    echo "🐳 Starting with Docker Compose..."
    docker-compose up -d
    
    echo "⏳ Waiting for services to be ready..."
    sleep 5
    
    echo "✅ Services started!"
    echo "📚 API Documentation: http://localhost:8000/docs"
    echo "🏥 Health Check: http://localhost:8000/api/v1/health"
    echo ""
    echo "View logs with: docker-compose logs -f app"
    
else
    echo "📦 Starting locally..."
    
    # Check if virtual environment exists
    if [ ! -d "venv" ]; then
        echo "Creating virtual environment..."
        python3 -m venv venv
    fi
    
    # Activate virtual environment
    source venv/bin/activate
    
    # Install dependencies
    echo "📥 Installing dependencies..."
    pip install -r requirements.txt
    
    # Run migrations
    echo "🔄 Running database migrations..."
    alembic upgrade head
    
    # Start the application
    echo "🎯 Starting application..."
    uvicorn app.main:app --reload
fi
