@echo off
REM Setup script for SurvivorShield backend (Windows)

echo.
echo 🛡️  SurvivorShield Backend Setup
echo ================================
echo.

REM Check if .env exists
if not exist .env (
    echo 📝 Creating .env file from .env.example...
    copy .env.example .env
    echo ✅ .env file created. Please update it with your configuration.
) else (
    echo ✅ .env file already exists.
)

REM Check if Docker is installed
docker --version >nul 2>&1
if errorlevel 1 (
    echo ❌ Docker is not installed. Please install Docker first.
    echo    Visit: https://docs.docker.com/get-docker/
    exit /b 1
)

echo ✅ Docker is installed.

REM Check if Docker Compose is installed
docker-compose --version >nul 2>&1
if errorlevel 1 (
    docker compose version >nul 2>&1
    if errorlevel 1 (
        echo ❌ Docker Compose is not installed. Please install Docker Compose first.
        echo    Visit: https://docs.docker.com/compose/install/
        exit /b 1
    )
)

echo ✅ Docker Compose is installed.

REM Build containers
echo.
echo 🔨 Building Docker containers...
docker-compose build

REM Start services
echo.
echo 🚀 Starting services...
docker-compose up -d

REM Wait for database to be ready
echo.
echo ⏳ Waiting for database to be ready...
timeout /t 5 /nobreak >nul

REM Run migrations
echo.
echo 📦 Running database migrations...
docker-compose exec web python manage.py migrate

echo.
echo ✅ Setup complete!
echo.
echo 🌐 Services are running:
echo    - API: http://localhost:8000
echo    - Admin: http://localhost:8000/admin
echo    - Swagger: http://localhost:8000/swagger/
echo    - ReDoc: http://localhost:8000/redoc/
echo.
echo 📚 Next steps:
echo    - Run 'make seed' to populate demo data
echo    - Run 'make test' to run tests
echo    - Run 'make logs' to view logs
echo.
