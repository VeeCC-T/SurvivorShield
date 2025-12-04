# GitHub Configuration

This directory contains GitHub-specific configuration files for the SurvivorShield backend repository.

## Contents

### Workflows

- **`workflows/test.yml`**: CI/CD pipeline that runs on pull requests and pushes to main
  - Runs linting checks (flake8, black)
  - Executes test suite with pytest
  - Generates coverage reports
  - Enforces 70% minimum code coverage
  - Uses PostgreSQL service container for database tests

### Branch Protection

- **`BRANCH_PROTECTION.md`**: Detailed guide for configuring branch protection rules via GitHub UI
- **`scripts/setup-branch-protection.sh`**: Automated script to configure branch protection using GitHub CLI

## Quick Start

### Setting Up CI/CD

The CI/CD workflow is automatically active once this repository is pushed to GitHub. No additional setup is required.

### Configuring Branch Protection

**Option 1: Manual Configuration (Recommended for first-time setup)**

Follow the step-by-step guide in [`BRANCH_PROTECTION.md`](BRANCH_PROTECTION.md).

**Option 2: Automated Setup (Requires GitHub CLI)**

```bash
# Install GitHub CLI if not already installed
# https://cli.github.com/

# Authenticate with GitHub
gh auth login

# Run the setup script
bash .github/scripts/setup-branch-protection.sh
```

## CI/CD Pipeline Details

### Triggers

- **Pull Requests**: Runs on all PRs targeting the `main` branch
- **Push to Main**: Runs after merges to ensure main branch integrity

### Jobs

1. **Checkout Code**: Retrieves the repository code
2. **Setup Python 3.11**: Configures Python environment with dependency caching
3. **Install Dependencies**: Installs all packages from `backend/requirements.txt`
4. **Linting - flake8**: Checks for syntax errors and code quality issues
5. **Linting - black**: Verifies code formatting compliance
6. **Run Tests**: Executes pytest with coverage reporting
7. **Check Coverage**: Fails if coverage is below 70%
8. **Upload Coverage**: Sends coverage reports to Codecov (optional)

### Environment Variables

The workflow sets the following environment variables for testing:

- `DATABASE_URL`: PostgreSQL connection string
- `SECRET_KEY`: Django secret key for testing
- `DEBUG`: Set to False for production-like testing
- `ALLOWED_HOSTS`: Allowed host names
- `ENCRYPTION_KEY`: Test encryption key
- `AI_MODE`: Set to 'mock' to avoid external API calls

### Services

- **PostgreSQL 15**: Database service container for integration tests
  - Health checks ensure database is ready before tests run
  - Automatically cleaned up after workflow completes

## Maintenance

### Updating Python Version

To update the Python version used in CI:

1. Edit `.github/workflows/test.yml`
2. Change the `python-version` value in the "Set up Python" step
3. Update `backend/Dockerfile` to match
4. Test locally before committing

### Adding New Linting Rules

To add additional linting tools:

1. Add the tool to `backend/requirements.txt`
2. Add a new step in `.github/workflows/test.yml`
3. Configure the tool's settings in the backend directory

### Modifying Coverage Threshold

To change the minimum coverage requirement:

1. Edit `backend/.coveragerc` and update `fail_under` value
2. Update the coverage check step in `.github/workflows/test.yml`
3. Ensure the values match in both files

## Troubleshooting

### Workflow Fails on First Run

- Ensure all dependencies are listed in `requirements.txt`
- Verify environment variables are correctly set
- Check that PostgreSQL service is healthy before tests run

### Coverage Below Threshold

- Run tests locally: `cd backend && pytest --cov=. --cov-report=term`
- Identify untested code: `coverage html` and open `htmlcov/index.html`
- Add tests for uncovered code paths

### Linting Failures

- Run linting locally before pushing:
  ```bash
  cd backend
  flake8 .
  black --check .
  ```
- Fix issues automatically: `black .`
- Review flake8 errors and fix manually

### Branch Protection Not Working

- Ensure the workflow has run at least once
- Verify status check names match exactly
- Check that "Require status checks to pass" is enabled
- See [`BRANCH_PROTECTION.md`](BRANCH_PROTECTION.md) for detailed troubleshooting

## Related Documentation

- [Testing Documentation](../backend/tests/README.md)
- [Coverage Configuration](../backend/.coveragerc)
- [Pytest Configuration](../backend/pytest.ini)
- [Requirements](../backend/requirements.txt)

## Requirements Validation

This CI/CD setup satisfies:

- **Requirement 13.3**: Automated test execution on pull requests
- **Requirement 13.4**: Automated linting checks (flake8, black)
- **Requirement 13.5**: Tests must pass before merge (via branch protection)
