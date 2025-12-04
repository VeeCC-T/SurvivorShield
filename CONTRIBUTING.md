# Contributing to SurvivorShield

Thank you for your interest in contributing to SurvivorShield! This document provides guidelines and instructions for contributing to the project.

## Table of Contents

- [Code of Conduct](#code-of-conduct)
- [Getting Started](#getting-started)
- [Development Workflow](#development-workflow)
- [Branch Naming Conventions](#branch-naming-conventions)
- [Pull Request Process](#pull-request-process)
- [Code Style Guidelines](#code-style-guidelines)
- [Testing Requirements](#testing-requirements)
- [Documentation](#documentation)
- [Commit Message Guidelines](#commit-message-guidelines)

## Code of Conduct

This project is committed to providing a welcoming and inclusive environment for all contributors. We expect all participants to:

- Be respectful and considerate in communication
- Welcome newcomers and help them get started
- Focus on what is best for the community
- Show empathy towards other community members
- Be open to constructive criticism

## Getting Started

### Prerequisites

Before you begin, ensure you have:

- Git installed
- Docker and Docker Compose installed (recommended)
- Python 3.11+ (for local development without Docker)
- PostgreSQL 15+ (for local development without Docker)
- A GitHub account

### Setting Up Your Development Environment

1. **Fork the repository** on GitHub

2. **Clone your fork**:
```bash
git clone https://github.com/YOUR_USERNAME/survivorshield-backend.git
cd survivorshield-backend
```

3. **Add upstream remote**:
```bash
git remote add upstream https://github.com/ORIGINAL_OWNER/survivorshield-backend.git
```

4. **Set up the development environment**:
```bash
# Copy environment file
cp .env.example .env

# Build and start services
make build
make up

# Run migrations
make migrate

# Seed demo data
make seed
```

5. **Verify the setup**:
```bash
# Run tests
make test

# Check linting
make lint
```

## Development Workflow

### 1. Create a Feature Branch

Always create a new branch for your work. Never commit directly to `main`.

```bash
# Update your local main branch
git checkout main
git pull upstream main

# Create a new feature branch
git checkout -b backend/your-feature-name
```

### 2. Make Your Changes

- Write clean, readable code
- Follow the code style guidelines
- Add tests for new functionality
- Update documentation as needed
- Keep commits focused and atomic

### 3. Test Your Changes

Before submitting a pull request:

```bash
# Run all tests
make test

# Check code coverage
make test-cov

# Run linting
make lint

# Format code
make format
```

### 4. Commit Your Changes

```bash
git add .
git commit -m "Brief description of changes"
```

See [Commit Message Guidelines](#commit-message-guidelines) for details.

### 5. Push to Your Fork

```bash
git push origin backend/your-feature-name
```

### 6. Create a Pull Request

- Go to your fork on GitHub
- Click "New Pull Request"
- Select your feature branch
- Fill out the PR template
- Submit the pull request

## Branch Naming Conventions

Use descriptive branch names that follow these patterns:

### Feature Branches

For new features or enhancements:

```
backend/<feature-name>
```

Examples:
- `backend/user-authentication`
- `backend/geo-filtering`
- `backend/ai-chat-support`
- `backend/file-upload-validation`

### Bugfix Branches

For bug fixes:

```
backend/fix/<issue-description>
```

Examples:
- `backend/fix/jwt-expiration`
- `backend/fix/file-upload-error`
- `backend/fix/geo-distance-calculation`
- `backend/fix/cors-configuration`

### Hotfix Branches

For urgent production fixes:

```
backend/hotfix/<critical-issue>
```

Examples:
- `backend/hotfix/security-vulnerability`
- `backend/hotfix/database-connection`

### Documentation Branches

For documentation-only changes:

```
backend/docs/<doc-name>
```

Examples:
- `backend/docs/api-documentation`
- `backend/docs/deployment-guide`

### Refactoring Branches

For code refactoring without changing functionality:

```
backend/refactor/<component-name>
```

Examples:
- `backend/refactor/authentication-service`
- `backend/refactor/report-serializers`

## Pull Request Process

### Before Submitting

Ensure your PR meets these requirements:

- [ ] Code follows the style guidelines
- [ ] All tests pass (`make test`)
- [ ] Code coverage is at least 70% (`make test-cov`)
- [ ] Linting passes (`make lint`)
- [ ] Code is formatted (`make format`)
- [ ] Documentation is updated
- [ ] CHANGELOG.md is updated
- [ ] Commit messages follow guidelines

### PR Template

When creating a pull request, include:

1. **Description**: Clear description of what the PR does
2. **Related Issues**: Link to related issues (e.g., "Fixes #123")
3. **Type of Change**: Feature, bugfix, documentation, etc.
4. **Testing**: How you tested the changes
5. **Screenshots**: If applicable (for UI changes)
6. **Checklist**: Complete the PR checklist

### Example PR Description

```markdown
## Description

Implements geo-filtering for resource discovery using the Haversine formula.

## Related Issues

Closes #45

## Type of Change

- [x] New feature
- [ ] Bug fix
- [ ] Documentation update
- [ ] Refactoring

## Testing

- Added unit tests for Haversine distance calculation
- Added property-based tests for geo-filtering
- Tested with various lat/lng coordinates
- Verified distance ordering is correct

## Checklist

- [x] Code follows style guidelines
- [x] Tests pass locally
- [x] Added tests for new functionality
- [x] Updated documentation
- [x] Updated CHANGELOG.md
- [x] Postman collection updated (if applicable)
```

### Review Process

1. **Automated Checks**: CI/CD pipeline runs automatically
   - Linting (flake8)
   - Code formatting (black)
   - Tests (pytest)
   - Coverage check (minimum 70%)

2. **Code Review**: At least one approval required
   - Reviewers check code quality
   - Reviewers verify tests are adequate
   - Reviewers ensure documentation is updated

3. **Conversations**: All conversations must be resolved

4. **Merge**: Once approved and checks pass, the PR can be merged

### After Merge

- Delete your feature branch
- Update your local main branch
- Close related issues

## Code Style Guidelines

### Python Code Style

We follow [PEP 8](https://pep8.org/) with some modifications:

#### General Rules

- **Line Length**: Maximum 100 characters (not 79)
- **Indentation**: 4 spaces (no tabs)
- **Quotes**: Use single quotes for strings (except docstrings)
- **Imports**: Group imports (standard library, third-party, local)

#### Formatting

We use `black` for automatic code formatting:

```bash
# Format all Python files
make format

# Check formatting without making changes
black --check backend/
```

#### Linting

We use `flake8` for linting:

```bash
# Run linting
make lint

# Configuration in backend/.flake8
```

#### Import Order

```python
# Standard library imports
import os
import sys
from datetime import datetime

# Third-party imports
from django.db import models
from rest_framework import serializers

# Local application imports
from authentication.models import User
from reports.serializers import ReportSerializer
```

#### Naming Conventions

- **Classes**: PascalCase (e.g., `UserSerializer`, `ReportViewSet`)
- **Functions/Methods**: snake_case (e.g., `create_user`, `validate_email`)
- **Constants**: UPPER_SNAKE_CASE (e.g., `MAX_FILE_SIZE`, `API_VERSION`)
- **Private Methods**: Prefix with underscore (e.g., `_internal_method`)

#### Docstrings

Use Google-style docstrings:

```python
def calculate_distance(lat1, lng1, lat2, lng2):
    """
    Calculate the distance between two points using the Haversine formula.
    
    Args:
        lat1 (float): Latitude of the first point
        lng1 (float): Longitude of the first point
        lat2 (float): Latitude of the second point
        lng2 (float): Longitude of the second point
    
    Returns:
        float: Distance in kilometers
    
    Example:
        >>> calculate_distance(40.7128, -74.0060, 34.0522, -118.2437)
        3935.746254609722
    """
    # Implementation
```

### Django-Specific Guidelines

#### Models

```python
class Report(models.Model):
    """Model representing an incident report."""
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4)
    title = models.CharField(max_length=255)
    description = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['created_at']),
        ]
    
    def __str__(self):
        return self.title
```

#### Serializers

```python
class ReportSerializer(serializers.ModelSerializer):
    """Serializer for Report model."""
    
    class Meta:
        model = Report
        fields = ['id', 'title', 'description', 'created_at']
        read_only_fields = ['id', 'created_at']
    
    def validate_title(self, value):
        """Validate that title is not empty."""
        if not value.strip():
            raise serializers.ValidationError('Title cannot be empty')
        return value
```

#### Views

```python
class ReportViewSet(viewsets.ModelViewSet):
    """
    ViewSet for managing reports.
    
    Provides CRUD operations for reports with appropriate permissions.
    """
    
    queryset = Report.objects.all()
    serializer_class = ReportSerializer
    permission_classes = [IsAuthenticatedOrReadOnly]
    
    def perform_create(self, serializer):
        """Save the report with the current user."""
        serializer.save(user=self.request.user)
```

## Testing Requirements

### Test Coverage

- Minimum 70% code coverage required
- All new features must include tests
- Bug fixes must include regression tests

### Test Types

#### Unit Tests

Test individual components in isolation:

```python
def test_user_creation():
    """Test that a user can be created with valid data."""
    user = User.objects.create_user(
        email='test@example.com',
        password='testpass123'
    )
    assert user.email == 'test@example.com'
    assert user.check_password('testpass123')
```

#### Property-Based Tests

Test properties that should hold for all inputs:

```python
from hypothesis import given, strategies as st

# **Feature: survivor-shield-backend, Property 21: Diary ciphertext round-trip**
@given(ciphertext=st.text(min_size=1))
def test_diary_ciphertext_roundtrip(authenticated_client, ciphertext):
    """For any ciphertext, storing and retrieving should return exact same value."""
    response = authenticated_client.post('/api/diary/', {
        'ciphertext': ciphertext
    })
    assert response.status_code == 201
    
    entry_id = response.json()['id']
    response = authenticated_client.get(f'/api/diary/{entry_id}/')
    assert response.json()['ciphertext'] == ciphertext
```

#### Integration Tests

Test end-to-end workflows:

```python
def test_report_submission_workflow(client, admin_client):
    """Test complete report submission and review workflow."""
    # Submit anonymous report
    response = client.post('/api/reports/', {
        'title': 'Test Report',
        'description': 'Test Description'
    })
    assert response.status_code == 201
    report_id = response.json()['id']
    
    # Admin reviews report
    response = admin_client.get(f'/api/reports/{report_id}/')
    assert response.status_code == 200
```

### Running Tests

```bash
# Run all tests
make test

# Run with coverage
make test-cov

# Run specific test file
docker-compose exec web pytest backend/tests/test_auth.py

# Run specific test
docker-compose exec web pytest backend/tests/test_auth.py::test_user_creation

# Run tests by marker
docker-compose exec web pytest -m unit
docker-compose exec web pytest -m property
```

### Test Markers

Use pytest markers to categorize tests:

```python
import pytest

@pytest.mark.unit
def test_user_model():
    """Unit test for User model."""
    pass

@pytest.mark.property
def test_authentication_property():
    """Property-based test for authentication."""
    pass

@pytest.mark.integration
def test_full_workflow():
    """Integration test for complete workflow."""
    pass
```

## Documentation

### Code Documentation

- Add docstrings to all classes, methods, and functions
- Use Google-style docstrings
- Include examples where helpful
- Document parameters, return values, and exceptions

### API Documentation

- Update OpenAPI schema when adding/modifying endpoints
- Add docstrings to view classes and methods
- Include example requests and responses
- Document authentication requirements

### README Updates

Update README.md when:
- Adding new features
- Changing setup instructions
- Modifying environment variables
- Updating dependencies

### Postman Collection

Update `docs/postman_collection.json` when:
- Adding new endpoints
- Modifying request/response formats
- Changing authentication methods

## Commit Message Guidelines

### Format

```
<type>(<scope>): <subject>

<body>

<footer>
```

### Type

- **feat**: New feature
- **fix**: Bug fix
- **docs**: Documentation changes
- **style**: Code style changes (formatting, no logic change)
- **refactor**: Code refactoring
- **test**: Adding or updating tests
- **chore**: Maintenance tasks (dependencies, build, etc.)

### Scope

The scope should be the module or component affected:

- `auth`: Authentication module
- `reports`: Reports module
- `resources`: Resources module
- `diary`: Diary module
- `ai`: AI chat module
- `safety`: Safety plan module
- `sos`: SOS module
- `tests`: Test-related changes
- `docs`: Documentation changes
- `ci`: CI/CD changes

### Examples

```
feat(auth): add JWT token refresh endpoint

Implements token refresh functionality to allow users to obtain
new access tokens without re-authenticating.

Closes #123
```

```
fix(reports): correct file upload validation

Fixed bug where files larger than 10MB were not being rejected
properly. Updated validation logic and added tests.

Fixes #456
```

```
docs(api): update OpenAPI schema for diary endpoints

Added missing request/response examples and updated field
descriptions for clarity.
```

```
test(resources): add property tests for geo-filtering

Added Hypothesis-based property tests to verify geo-filtering
correctness across various coordinate inputs.
```

## Questions or Need Help?

- 💬 Open a discussion on GitHub
- 📖 Check existing documentation
- 🐛 Search existing issues
- 📧 Contact maintainers

## Thank You!

Your contributions help make SurvivorShield better for everyone. We appreciate your time and effort!
