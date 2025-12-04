# SurvivorShield Backend - Quick Start Guide

## Prerequisites

- Docker and Docker Compose installed
- Git installed

## Setup (5 minutes)

### Option 1: Automated Setup (Recommended)

**On Linux/Mac:**
```bash
chmod +x scripts/setup.sh
./scripts/setup.sh
```

**On Windows:**
```cmd
scripts\setup.bat
```

### Option 2: Manual Setup

1. **Copy environment file:**
   ```bash
   cp .env.example .env
   ```

2. **Build and start services:**
   ```bash
   make build
   make up
   ```

3. **Verify services are running:**
   ```bash
   make logs
   ```

## Verify Installation

1. **Check health endpoint:**
   - Open browser: http://localhost:8000/health/
   - Should return: `{"status": "healthy", "version": "1.0.0", "ai_mode": "mock"}`

2. **Check API documentation:**
   - Swagger UI: http://localhost:8000/swagger/
   - ReDoc: http://localhost:8000/redoc/

3. **Check admin panel:**
   - Admin: http://localhost:8000/admin/
   - (You'll need to create a superuser first - see below)

## Create Admin User

```bash
docker-compose exec web python manage.py createsuperuser
```

Or use the Makefile:
```bash
make shell
# Then in the Django shell:
from django.contrib.auth import get_user_model
User = get_user_model()
User.objects.create_superuser('admin@example.com', 'admin123')
exit()
```

## Populate Demo Data

```bash
make seed
```

This creates:
- Admin account: `admin@example.com` / `admin123`
- Regular user: `user@example.com` / `user123`
- 20+ demo resources

## Common Commands

```bash
# View logs
make logs

# Run tests
make test

# Run tests with coverage
make test-cov

# Access Django shell
make shell

# Run migrations
make migrate

# Stop services
make down

# Restart services
make restart

# Clean everything (removes volumes)
make clean
```

## Troubleshooting

### Port 8000 already in use
```bash
# Find and stop the process using port 8000
# On Linux/Mac:
lsof -ti:8000 | xargs kill -9

# On Windows:
netstat -ano | findstr :8000
taskkill /PID <PID> /F
```

### Database connection errors
```bash
# Restart services
make down
make up

# Check database logs
docker-compose logs db
```

### Permission errors (Linux/Mac)
```bash
# Make scripts executable
chmod +x scripts/setup.sh
chmod +x backend/manage.py
```

## Next Steps

1. ✅ Verify installation (health check)
2. ✅ Create admin user
3. ✅ Populate demo data
4. 📖 Read the full README.md
5. 🔧 Start implementing features (see tasks.md)
6. 🧪 Run tests regularly
7. 📚 Explore API documentation

## Project Structure

```
survivorshield-backend/
├── backend/                    # Django application
│   ├── survivorshield/        # Project settings
│   ├── tests/                 # Test files
│   ├── manage.py              # Django management script
│   ├── requirements.txt       # Python dependencies
│   └── Dockerfile             # Docker configuration
├── scripts/                   # Setup scripts
├── docker-compose.yml         # Docker Compose configuration
├── Makefile                   # Common commands
├── .env.example              # Environment variables template
└── README.md                 # Full documentation
```

## Environment Configuration

Key environment variables in `.env`:

- `SECRET_KEY`: Django secret key (change in production!)
- `DEBUG`: Set to `False` in production
- `AI_MODE`: `mock` for development, `live` for production
- `OPENAI_API_KEY`: Required when `AI_MODE=live`
- `ENCRYPTION_KEY`: For field-level encryption

Generate a secure secret key:
```bash
python -c "import secrets; print(secrets.token_urlsafe(50))"
```

## Support

- 📖 Full documentation: README.md
- 🐛 Issues: [GitHub Issues]
- 💬 Questions: [Contact]

Happy coding! 🛡️
