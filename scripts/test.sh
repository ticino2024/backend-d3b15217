#!/bin/bash

# Recipe Sharing Platform API - Test Script

set -e

echo "🧪 Running tests..."

# Activate virtual environment if it exists
if [ -d "venv" ]; then
    source venv/bin/activate
fi

# Run pytest with coverage
pytest -v --cov=app --cov-report=html --cov-report=term-missing

echo ""
echo "✅ Tests completed!"
echo "📊 Coverage report generated in htmlcov/index.html"
