.PHONY: help build up down restart logs shell migrate makemigrations seed test test-cov lint format clean

help:
	@echo "SurvivorShield Backend - Available Commands:"
	@echo "  make build        - Build Docker containers"
	@echo "  make up           - Start all services"
	@echo "  make down         - Stop all services"
	@echo "  make restart      - Restart all services"
	@echo "  make logs         - View logs from all services"
	@echo "  make shell        - Open Django shell"
	@echo "  make migrate      - Run database migrations"
	@echo "  make makemigrations - Create new migrations"
	@echo "  make seed         - Populate database with demo data"
	@echo "  make test         - Run all tests"
	@echo "  make test-cov     - Run tests with coverage report"
	@echo "  make lint         - Run code linting (flake8)"
	@echo "  make format       - Format code with black"
	@echo "  make clean        - Remove containers and volumes"

build:
	docker-compose build

up:
	docker-compose up -d
	@echo "Services started. API available at http://localhost:8000"
	@echo "Admin panel at http://localhost:8000/admin"
	@echo "API docs at http://localhost:8000/swagger/"

down:
	docker-compose down

restart:
	docker-compose restart

logs:
	docker-compose logs -f

shell:
	docker-compose exec web python manage.py shell

migrate:
	docker-compose exec web python manage.py migrate

makemigrations:
	docker-compose exec web python manage.py makemigrations

seed:
	docker-compose exec web python manage.py seed_data

test:
	docker-compose exec web pytest

test-cov:
	docker-compose exec web pytest --cov=. --cov-report=html --cov-report=term

lint:
	docker-compose exec web flake8 .

format:
	docker-compose exec web black .

clean:
	docker-compose down -v
	@echo "Containers and volumes removed"
