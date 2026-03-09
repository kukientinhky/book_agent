#!/bin/bash
set -e

echo "📚 BookWise AI - Starting initialization..."

# Wait for any dependencies to be ready
sleep 2

# Check if database needs initialization
if [ ! -f "/app/data/books.db" ]; then
    echo "🔧 Database not found. Initializing with sample data..."
    python scripts/init_data.py
    echo "✅ Database initialized successfully"
else
    echo "✅ Database already exists"
fi

# Check if ChromaDB directory exists
if [ ! -d "/app/data/chroma_db" ]; then
    echo "🔧 Creating ChromaDB directory..."
    mkdir -p /app/data/chroma_db
fi

# Check environment variables
if [ -z "$OPENROUTER_API_KEY" ]; then
    echo "⚠️  WARNING: OPENROUTER_API_KEY is not set!"
    echo "   The application will not be able to use LLM features."
fi

echo "✅ Initialization complete"
echo "🚀 Starting application..."

# Execute the CMD from Dockerfile or docker-compose
exec "$@"
