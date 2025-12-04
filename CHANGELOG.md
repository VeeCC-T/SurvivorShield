# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Added
### Changed
### Deprecated
### Removed
### Fixed
### Security

## [1.0.0] - 2024-12-04

### Added

#### Core Features
- JWT-based authentication system with signup, login, and token refresh endpoints
- Anonymous and authenticated incident reporting with file attachment support
- Geo-filtered resource discovery with Haversine distance calculation
- Encrypted diary entry storage with client-side encryption support
- AI-powered trauma-informed chat support with mock and live modes
- Safety plan management with JSON-based storage
- SOS alert functionality with contact preferences and location tracking

#### API & Documentation
- Comprehensive OpenAPI 3.0 specification with drf-spectacular
- Interactive Swagger UI at `/swagger/`
- ReDoc documentation at `/redoc/`
- Postman collection with example requests for all endpoints
- Client-side encryption helper functions for JavaScript

#### Security & Privacy
- Field-level encryption using PyNaCl (libsodium)
- File upload validation (size limits, MIME type checking)
- Rate limiting on AI chat endpoints (10 requests/minute)
- CORS configuration for frontend integration
- Anonymous reporting capability (no authentication required)

#### Admin Features
- Django admin panel for report review
- CSV export functionality for reports
- Resource management through admin interface
- Admin review tracking with `reviewed_by` field

#### Testing & Quality
- Comprehensive test suite with pytest and pytest-django
- Property-based testing with Hypothesis (100+ iterations per property)
- 70%+ code coverage requirement
- Unit tests for all models, serializers, and views
- Integration tests for end-to-end workflows

#### DevOps & Infrastructure
- Docker containerization with docker-compose
- PostgreSQL 15+ database support
- Redis support for caching and rate limiting (optional)
- GitHub Actions CI/CD pipeline
- Automated linting (flake8) and formatting (black)
- Database seed script with demo data

#### Developer Experience
- Makefile with common development commands
- Environment variable configuration with `.env.example`
- Comprehensive README with setup instructions
- Architecture diagrams using Mermaid
- Branch protection rules and PR templates

### Security
- Passwords hashed using PBKDF2 with SHA256
- JWT tokens with configurable expiration (access: 15min, refresh: 7 days)
- Files stored with UUID-based names to prevent path traversal
- SQL injection prevention through Django ORM
- XSS prevention through DRF serialization

---

## How to Use This Changelog

### For Developers

When making changes to the codebase:

1. Add your changes to the `[Unreleased]` section under the appropriate category
2. Use present tense ("Add feature" not "Added feature")
3. Reference issue/PR numbers when applicable
4. Group related changes together

### Categories

- **Added**: New features or functionality
- **Changed**: Changes to existing functionality
- **Deprecated**: Features that will be removed in future versions
- **Removed**: Features that have been removed
- **Fixed**: Bug fixes
- **Security**: Security-related changes or fixes

### When Releasing

1. Move changes from `[Unreleased]` to a new version section
2. Add the release date in YYYY-MM-DD format
3. Update the version number in `version.txt`
4. Create a git tag for the release
5. Update `BREAKING_CHANGES.md` if there are breaking changes

### Example Entry

```markdown
## [1.1.0] - 2024-12-15

### Added
- New endpoint for bulk resource import (#123)
- Support for multiple file attachments per report (#124)

### Changed
- Increased JWT access token lifetime to 30 minutes (#125)
- Updated OpenAI API to use GPT-4 by default (#126)

### Fixed
- Fixed geo-filtering bug with negative coordinates (#127)
- Resolved race condition in chat session creation (#128)

### Security
- Updated dependencies to patch security vulnerabilities (#129)
```

### Version Numbering

We follow [Semantic Versioning](https://semver.org/):

- **MAJOR** version (X.0.0): Incompatible API changes
- **MINOR** version (0.X.0): New functionality in a backwards-compatible manner
- **PATCH** version (0.0.X): Backwards-compatible bug fixes

### Links

- [Keep a Changelog](https://keepachangelog.com/en/1.0.0/)
- [Semantic Versioning](https://semver.org/spec/v2.0.0.html)
- [Breaking Changes Documentation](BREAKING_CHANGES.md)
- [Contributing Guidelines](CONTRIBUTING.md)
