# Testing Infrastructure

This document describes the testing infrastructure for the SurvivorShield backend.

## Overview

The testing infrastructure is configured to support:
- Unit tests for individual components
- Property-based tests using Hypothesis
- Integration tests for end-to-end workflows
- Code coverage tracking with a 70% minimum threshold

## Configuration Files

### pytest.ini
- Configures pytest with Django settings
- Defines test markers (unit, property, integration)
- Sets up test discovery patterns
- Configures verbose output and strict marker checking

### .coveragerc
- Sets coverage target to 70%
- Excludes migrations, tests, and configuration files
- Enables branch coverage
- Configures HTML coverage reports in `htmlcov/` directory

### conftest.py
- Configures Hypothesis to run minimum 100 iterations per property test
- Defines custom Hypothesis strategies for models:
  - `user_data()` - Generate valid user data
  - `report_data()` - Generate valid report data
  - `resource_data()` - Generate valid resource data
  - `diary_entry_data()` - Generate valid diary entry data
  - `safety_plan_data()` - Generate valid safety plan data
- Provides comprehensive test fixtures (see below)

## Test Fixtures

The following fixtures are available in all tests:

### User Fixtures
- `user` - Regular user (user@example.com)
- `admin_user` - Admin user with staff/superuser privileges
- `another_user` - Another regular user for cross-user testing

### Client Fixtures
- `client` - Unauthenticated API client
- `authenticated_client` - API client authenticated as regular user
- `admin_client` - API client authenticated as admin user
- `another_authenticated_client` - API client authenticated as another user

### Model Fixtures
- `report` - Sample report associated with user
- `anonymous_report` - Sample report with no user association
- `resource` - Sample resource (shelter in New York)
- `multiple_resources` - List of resources at different locations
- `diary_entry` - Sample diary entry with encrypted content
- `safety_plan` - Sample safety plan with all required fields
- `chat_session` - Sample chat session with message history
- `sos_log` - Sample SOS log entry

## Running Tests

### Run all tests
```bash
pytest
```

### Run with coverage
```bash
pytest --cov=. --cov-report=html
```

### Run specific test types
```bash
# Unit tests only
pytest -m unit

# Property-based tests only
pytest -m property

# Integration tests only
pytest -m integration
```

### Run specific test file
```bash
pytest tests/test_auth_properties.py
```

### Run specific test
```bash
pytest tests/test_auth_properties.py::TestAuthenticationProperties::test_successful_signup_returns_jwt_tokens
```

### Run with verbose output
```bash
pytest -v
```

## Test Markers

Tests can be marked with the following markers:

- `@pytest.mark.unit` - Unit tests for individual components
- `@pytest.mark.property` - Property-based tests using Hypothesis
- `@pytest.mark.integration` - Integration tests for end-to-end workflows

Example:
```python
@pytest.mark.unit
def test_user_creation(user):
    assert user.email == 'user@example.com'

@pytest.mark.property
@given(email=st.emails(), password=st.text(min_size=8))
def test_signup_property(email, password):
    # Property test logic
    pass
```

## Coverage Requirements

- Minimum coverage: 70%
- Coverage excludes:
  - Migrations
  - Test files
  - Configuration files (settings.py, wsgi.py, asgi.py)
  - App configuration (apps.py)
  - Package initialization files (__init__.py)

View coverage report:
```bash
pytest --cov=. --cov-report=html
# Open htmlcov/index.html in browser
```

## Hypothesis Configuration

Property-based tests use Hypothesis with the following configuration:
- Minimum 100 examples per test
- No deadline for test execution
- Suppresses `too_slow` health check for database operations

Custom strategies are available in `conftest.py` for generating test data that matches model constraints.

## Database Configuration

Tests use an in-memory SQLite database for speed:
- Database is created fresh for each test session
- Migrations are applied automatically
- Database is destroyed after tests complete

## Best Practices

1. **Use fixtures** - Leverage existing fixtures instead of creating test data manually
2. **Mark your tests** - Use appropriate markers (unit, property, integration)
3. **Write properties** - For universal behaviors, write property-based tests
4. **Write examples** - For specific scenarios, write unit tests
5. **Check coverage** - Ensure new code has adequate test coverage
6. **Run tests locally** - Before pushing, run tests with coverage

## CI/CD Integration

Tests are automatically run in CI/CD pipeline:
- On every pull request
- On pushes to main branch
- Coverage must be >= 70% to pass
- All tests must pass before merge

## Troubleshooting

### Tests are slow
- Property tests run 100 examples by default, which can be slow
- Use `@settings(max_examples=10)` for faster iteration during development
- Remember to restore to 100 before committing

### Coverage is below 70%
- Run `pytest --cov=. --cov-report=html` to see which files need more tests
- Focus on testing core business logic
- Don't worry about 100% coverage on simple getters/setters

### Hypothesis generates invalid data
- Check your custom strategies in conftest.py
- Use `@st.composite` to create complex data generators
- Add filters with `.filter()` to exclude invalid cases

### Database errors
- Ensure migrations are up to date: `python manage.py migrate`
- Check that test database is using SQLite in-memory
- Clear pytest cache: `pytest --cache-clear`
