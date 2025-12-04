# Authentication App

This Django app provides custom user authentication for SurvivorShield.

## Custom User Model

The `User` model extends Django's `AbstractUser` with the following customizations:

- **UUID Primary Key**: Uses UUID instead of integer for better security and scalability
- **Email Authentication**: Uses email as the USERNAME_FIELD instead of username
- **Additional Fields**:
  - `is_admin`: Boolean flag for admin privileges
  - `created_at`: Timestamp of account creation

## Running Migrations

To create and apply migrations for this app:

```bash
# Using Docker (recommended)
docker compose exec web python manage.py makemigrations
docker compose exec web python manage.py migrate

# Or if containers are not running yet
docker compose up -d
docker compose exec web python manage.py migrate
```

## Model Schema

```python
User:
  - id: UUIDField (primary key)
  - email: EmailField (unique, used for login)
  - password: CharField (hashed)
  - is_admin: BooleanField
  - created_at: DateTimeField
  - is_staff: BooleanField (inherited)
  - is_active: BooleanField (inherited)
  - is_superuser: BooleanField (inherited)
  - date_joined: DateTimeField (inherited)
  - last_login: DateTimeField (inherited)
```

## Requirements Validation

This implementation satisfies **Requirement 2.1**:
- Custom User model with email as USERNAME_FIELD ✓
- UUID primary key ✓
- is_admin field ✓
- created_at timestamp ✓
- Migrations created ✓
