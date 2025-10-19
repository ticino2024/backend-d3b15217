#!/bin/bash

# Recipe Sharing Platform API - Migration Script

set -e

# Activate virtual environment if it exists
if [ -d "venv" ]; then
    source venv/bin/activate
fi

case "$1" in
    create)
        if [ -z "$2" ]; then
            echo "Usage: $0 create <migration_name>"
            exit 1
        fi
        echo "📝 Creating new migration: $2"
        alembic revision --autogenerate -m "$2"
        ;;
    upgrade)
        echo "⬆️  Applying migrations..."
        alembic upgrade head
        ;;
    downgrade)
        echo "⬇️  Rolling back migration..."
        alembic downgrade -1
        ;;
    current)
        echo "📍 Current migration:"
        alembic current
        ;;
    history)
        echo "📜 Migration history:"
        alembic history
        ;;
    *)
        echo "Usage: $0 {create|upgrade|downgrade|current|history} [migration_name]"
        exit 1
        ;;
esac

echo "✅ Done!"
