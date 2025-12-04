#!/bin/bash
# Setup script for SurvivorShield backend

echo "🛡️  SurvivorShield Backend Setup"
echo "================================"
echo ""

# Check if .env exists
if [ ! -f .env ]; then
    echo "📝 Creating .env file from .env.example..."
    cp .env.example .env
    echo "✅ .env file created. Please update it with your configuration."
else
    echo "✅ .env file already exists."
fi

# Check if Docker is installed
if ! command -v docker &> /dev/null; then
    echo "❌ Docker is not installed. Please install Docker first."
    echo "   Visit: https://docs.docker.com/get-docker/"
    exit 1
fi

echo "✅ Docker is installed."

# Check if Docker Compose is installed
if ! command -v docker-compose &> /dev/null && ! docker compose version &> /dev/null; then
    echo "❌ Docker Compose is not installed. Please install Docker Compose first."
    echo "   Visit: https://docs.docker.com/compose/install/"
    exit 1
fi

echo "✅ Docker Compose is installed."

# Build containers
echo ""
echo "🔨 Building Docker containers..."
docker-compose build

# Start services
echo ""
echo "🚀 Starting services..."
docker-compose up -d

# Wait for database to be ready
echo ""
echo "⏳ Waiting for database to be ready..."
sleep 5

# Run migrations
echo ""
echo "📦 Running database migrations..."
docker-compose exec web python manage.py migrate

echo ""
echo "✅ Setup complete!"
echo ""
echo "🌐 Services are running:"
echo "   - API: http://localhost:8000"
echo "   - Admin: http://localhost:8000/admin"
echo "   - Swagger: http://localhost:8000/swagger/"
echo "   - ReDoc: http://localhost:8000/redoc/"
echo ""
echo "📚 Next steps:"
echo "   - Run 'make seed' to populate demo data"
echo "   - Run 'make test' to run tests"
echo "   - Run 'make logs' to view logs"
echo ""
