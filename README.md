# SurvivorShield Backend

Secure REST API backend for a survivor support application that provides anonymous reporting, resource discovery, AI-powered chat support, encrypted diary storage, and safety planning features.

## Table of Contents

- [Overview](#overview)
- [Features](#features)
- [Architecture](#architecture)
- [Technology Stack](#technology-stack)
- [Quick Start](#quick-start)
- [Environment Variables](#environment-variables)
- [API Documentation](#api-documentation)
- [Testing](#testing)
- [Encryption](#encryption)
- [Deployment](#deployment)
- [Contributing](#contributing)
- [Support](#support)

## Overview

SurvivorShield is a Django REST Framework (DRF) based API that provides secure, privacy-focused services for survivors of trauma. The system architecture emphasizes:

- **Privacy by Design**: Client-side encryption for sensitive data, anonymous reporting capabilities
- **Security**: JWT authentication, field-level encryption, file upload validation
- **Developer Experience**: Comprehensive OpenAPI documentation, Postman collections, Docker containerization
- **Trauma-Informed AI**: Mock and live AI chat modes with carefully crafted prompts
- **Scalability**: Stateless authentication, PostgreSQL database, containerized deployment

The backend serves as a complete API layer that frontend applications can integrate with, providing both mock and production-ready endpoints.

## Features

- 🔐 **JWT-based Authentication**: Secure, stateless authentication with access and refresh tokens
- 📝 **Anonymous Incident Reporting**: Submit reports with optional file attachments without requiring authentication
- 🗺️ **Geo-filtered Resource Discovery**: Find nearby support resources using location-based search
- 🔒 **Encrypted Diary Entries**: Store private thoughts with client-side encryption for maximum privacy
- 🤖 **AI-powered Chat Support**: Trauma-informed AI chatbot with mock and live modes
- 📋 **Safety Plan Management**: Create and manage personalized safety plans
- 🚨 **SOS Alert Functionality**: Emergency alert system with contact preferences
- 👨‍💼 **Django Admin Panel**: Review reports and manage resources through admin interface
- 📚 **Comprehensive API Documentation**: Interactive Swagger UI and ReDoc documentation
- ✅ **Property-Based Testing**: Extensive test coverage with Hypothesis for correctness guarantees

## Architecture

### High-Level Architecture

```mermaid
graph TB
    subgraph "Client Layer"
        FE[Frontend Application]
        POSTMAN[Postman/API Testing]
    end
    
    subgraph "API Gateway"
        NGINX[Nginx/Reverse Proxy]
    end
    
    subgraph "Application Layer"
        DJANGO[Django + DRF]
        AUTH[JWT Authentication]
        ADMIN[Django Admin Panel]
    end
    
    subgraph "Service Layer"
        REPORTS[Report Service]
        RESOURCES[Resource Service]
        DIARY[Diary Service]
        AI[AI Chat Service]
        SAFETY[Safety Plan Service]
        SOS[SOS Service]
    end
    
    subgraph "Data Layer"
        PG[(PostgreSQL)]
        REDIS[(Redis - Optional)]
        FILES[File Storage]
    end
    
    subgraph "External Services"
        OPENAI[OpenAI API]
    end
    
    FE --> NGINX
    POSTMAN --> NGINX
    NGINX --> DJANGO
    DJANGO --> AUTH
    DJANGO --> ADMIN
    DJANGO --> REPORTS
    DJANGO --> RESOURCES
    DJANGO --> DIARY
    DJANGO --> AI
    DJANGO --> SAFETY
    DJANGO --> SOS
    REPORTS --> PG
    RESOURCES --> PG
    DIARY --> PG
    AI --> PG
    SAFETY --> PG
    SOS --> PG
    REPORTS --> FILES
    AI -.->|Live Mode| OPENAI
    AUTH -.->|Rate Limiting| REDIS
```

### Deployment Architecture

```mermaid
graph LR
    subgraph "Docker Compose"
        WEB[Django Container]
        DB[PostgreSQL Container]
        REDIS_C[Redis Container - Optional]
    end
    
    WEB --> DB
    WEB --> REDIS_C
```

## Technology Stack

- **Framework**: Django 4.2+ with Django REST Framework 3.14+
- **Database**: PostgreSQL 15+
- **Authentication**: JWT (djangorestframework-simplejwt)
- **Encryption**: PyNaCl (libsodium)
- **API Documentation**: drf-spectacular (OpenAPI 3.0)
- **Testing**: pytest, pytest-django, hypothesis
- **Property-Based Testing**: Hypothesis for correctness verification
- **Containerization**: Docker, docker-compose
- **CI/CD**: GitHub Actions
- **AI Integration**: OpenAI Python SDK (optional)

## Quick Start

### Prerequisites

- Docker and Docker Compose
- Git

### Setup

1. Clone the repository:
```bash
git clone <repository-url>
cd survivorshield-backend
```

2. Copy the environment file:
```bash
cp .env.example .env
```

3. Update the `.env` file with your configuration (especially `SECRET_KEY` for production)

4. Build and start the services:
```bash
make build
make up
```

5. The API will be available at:
   - API: http://localhost:8000
   - Admin Panel: http://localhost:8000/admin
   - Swagger UI: http://localhost:8000/swagger/
   - ReDoc: http://localhost:8000/redoc/

### Seed Demo Data

To populate the database with demo resources and test accounts:

```bash
make seed
```

This creates:
- Admin account: `admin@example.com` / `admin123`
- Regular user: `user@example.com` / `user123`
- 20+ demo resources across different categories

## Available Commands

```bash
make help          # Show all available commands
make build         # Build Docker containers
make up            # Start all services
make down          # Stop all services
make restart       # Restart all services
make logs          # View logs from all services
make shell         # Open Django shell
make migrate       # Run database migrations
make makemigrations # Create new migrations
make seed          # Populate database with demo data
make test          # Run all tests
make test-cov      # Run tests with coverage report
make lint          # Run code linting (flake8)
make format        # Format code with black
make clean         # Remove containers and volumes
```

## Local Development (without Docker)

If you prefer to run without Docker:

1. Create a virtual environment:
```bash
cd backend
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Set up PostgreSQL locally and update `.env` with connection details

4. Run migrations:
```bash
python manage.py migrate
```

5. Start the development server:
```bash
python manage.py runserver
```

## Environment Variables

The application uses environment variables for configuration. Copy `.env.example` to `.env` and update the values as needed.

### Required Variables

| Variable | Description | Example | Required |
|----------|-------------|---------|----------|
| `SECRET_KEY` | Django secret key for cryptographic signing. Must be at least 50 characters in production. | `your-secret-key-here-min-50-chars` | Yes |
| `DEBUG` | Enable debug mode. Set to `False` in production. | `True` / `False` | Yes |
| `ALLOWED_HOSTS` | Comma-separated list of allowed host/domain names. | `localhost,127.0.0.1,yourdomain.com` | Yes |

### Database Configuration

| Variable | Description | Example | Required |
|----------|-------------|---------|----------|
| `DB_NAME` | PostgreSQL database name | `survivorshield` | Yes |
| `DB_USER` | PostgreSQL username | `postgres` | Yes |
| `DB_PASSWORD` | PostgreSQL password | `postgres` | Yes |
| `DB_HOST` | PostgreSQL host | `db` (Docker) / `localhost` (local) | Yes |
| `DB_PORT` | PostgreSQL port | `5432` | Yes |

### Security & Encryption

| Variable | Description | Example | Required |
|----------|-------------|---------|----------|
| `ENCRYPTION_KEY` | Key for server-side field-level encryption. Generate with: `python -c "import secrets; print(secrets.token_urlsafe(32))"` | `your-generated-encryption-key` | Yes |
| `CORS_ALLOWED_ORIGINS` | Comma-separated list of allowed frontend URLs for CORS | `http://localhost:3000,https://yourdomain.com` | Yes |

### AI Chat Configuration

| Variable | Description | Example | Required |
|----------|-------------|---------|----------|
| `AI_MODE` | AI service mode: `mock` for development (no API calls), `live` for production (requires OpenAI API key) | `mock` / `live` | Yes |
| `OPENAI_API_KEY` | OpenAI API key for live AI mode. Get from https://platform.openai.com/api-keys | `sk-...` | Only if `AI_MODE=live` |
| `OPENAI_MODEL` | OpenAI model to use | `gpt-3.5-turbo` / `gpt-4` | No (defaults to `gpt-3.5-turbo`) |

### Optional Configuration

| Variable | Description | Example | Required |
|----------|-------------|---------|----------|
| `REDIS_URL` | Redis connection URL for caching and rate limiting | `redis://localhost:6379/0` | No |
| `MAX_UPLOAD_SIZE` | Maximum file upload size in bytes | `10485760` (10MB) | No (defaults to 10MB) |

### Generating Secure Keys

Generate a secure `SECRET_KEY`:
```bash
python -c "import secrets; print(secrets.token_urlsafe(50))"
```

Generate a secure `ENCRYPTION_KEY`:
```bash
python -c "import secrets; print(secrets.token_urlsafe(32))"
```

### Example .env File

See `.env.example` for a complete example configuration file.

## Testing

Run all tests:
```bash
make test
```

Run tests with coverage:
```bash
make test-cov
```

Run specific test markers:
```bash
docker-compose exec web pytest -m unit
docker-compose exec web pytest -m property
docker-compose exec web pytest -m integration
```

## CI/CD Pipeline

The project includes a GitHub Actions workflow that automatically runs tests, linting, and coverage checks on every pull request and push to the main branch.

### Automated Checks

The CI/CD pipeline performs the following checks:

1. **Code Linting**:
   - `flake8`: Checks for syntax errors and code quality issues
   - `black`: Verifies code formatting compliance

2. **Test Execution**:
   - Runs all unit tests, property-based tests, and integration tests
   - Uses PostgreSQL service container for database tests
   - Generates coverage reports

3. **Coverage Validation**:
   - Enforces minimum 70% code coverage
   - Fails the build if coverage threshold is not met

### Branch Protection

The main branch is protected with the following rules:

- ✅ Pull requests required before merging
- ✅ At least 1 code review approval required
- ✅ All status checks must pass (tests, linting, coverage)
- ✅ Conversations must be resolved
- ✅ Branch must be up to date before merging

### Setting Up Branch Protection

For repository administrators, see [`.github/BRANCH_PROTECTION.md`](.github/BRANCH_PROTECTION.md) for detailed instructions on configuring branch protection rules.

Alternatively, use the automated setup script:

```bash
# Requires GitHub CLI (gh)
bash .github/scripts/setup-branch-protection.sh
```

### Local Pre-Commit Checks

Before pushing code, run these checks locally:

```bash
# Run linting
make lint

# Format code
make format

# Run tests with coverage
make test-cov
```

For more details, see [`.github/README.md`](.github/README.md).

## API Documentation

Once the server is running, access the interactive API documentation:

- **Swagger UI**: http://localhost:8000/swagger/
- **ReDoc**: http://localhost:8000/redoc/
- **OpenAPI Schema**: http://localhost:8000/api/schema/

### Additional Documentation

- **Postman Collection**: `backend/docs/postman_collection.json` - Import into Postman for API testing
- **Mock Server Guide**: `backend/docs/MOCK_SERVER_GUIDE.md` - Complete guide for using mock mode
- **OpenAPI Verification**: `backend/docs/OPENAPI_VERIFICATION.md` - Schema verification details
- **Postman Verification**: `backend/docs/POSTMAN_VERIFICATION.md` - Collection testing details

### Mock Mode for Development

The backend supports a **mock mode** that allows frontend development without external dependencies:

```bash
# Set in .env file
AI_MODE=mock
```

In mock mode:
- ✅ AI chat works without OpenAI API key
- ✅ Predictable, trauma-informed responses
- ✅ No rate limits or API costs
- ✅ Offline development supported

See `backend/docs/MOCK_SERVER_GUIDE.md` for complete details.

## Project Structure

```
survivorshield-backend/
├── backend/
│   ├── survivorshield/        # Django project settings
│   │   ├── settings.py
│   │   ├── urls.py
│   │   └── wsgi.py
│   ├── manage.py
│   ├── requirements.txt
│   ├── Dockerfile
│   └── pytest.ini
├── docker-compose.yml
├── Makefile
├── .env.example
├── .gitignore
└── README.md
```

## Encryption

SurvivorShield supports both client-side and server-side encryption for sensitive data. The choice depends on your privacy and functionality requirements.

### Client-Side Encryption (Recommended for Diary Entries)

Client-side encryption provides maximum privacy by ensuring the server never has access to plaintext data. This is the recommended approach for highly sensitive data like diary entries.

#### JavaScript Encryption Helper

Use the Web Crypto API to encrypt data in the browser before sending it to the server:

```javascript
/**
 * Encrypt a diary entry using AES-GCM with PBKDF2 key derivation.
 * 
 * @param {string} plaintext - The text to encrypt
 * @param {string} password - User's password for key derivation
 * @returns {Promise<string>} Base64-encoded ciphertext (includes IV)
 */
async function encryptDiaryEntry(plaintext, password) {
  const encoder = new TextEncoder();
  
  // Derive key from password using PBKDF2
  const keyMaterial = await window.crypto.subtle.importKey(
    'raw',
    encoder.encode(password),
    'PBKDF2',
    false,
    ['deriveBits', 'deriveKey']
  );
  
  const key = await window.crypto.subtle.deriveKey(
    {
      name: 'PBKDF2',
      salt: encoder.encode('survivor-shield-salt'), // Use unique salt per user in production
      iterations: 100000,
      hash: 'SHA-256'
    },
    keyMaterial,
    { name: 'AES-GCM', length: 256 },
    false,
    ['encrypt']
  );
  
  // Generate random IV (Initialization Vector)
  const iv = window.crypto.getRandomValues(new Uint8Array(12));
  
  // Encrypt the data
  const ciphertext = await window.crypto.subtle.encrypt(
    { name: 'AES-GCM', iv: iv },
    key,
    encoder.encode(plaintext)
  );
  
  // Combine IV and ciphertext, encode as base64
  const combined = new Uint8Array(iv.length + ciphertext.byteLength);
  combined.set(iv);
  combined.set(new Uint8Array(ciphertext), iv.length);
  
  return btoa(String.fromCharCode(...combined));
}

/**
 * Decrypt a diary entry encrypted with encryptDiaryEntry.
 * 
 * @param {string} ciphertext - Base64-encoded ciphertext (includes IV)
 * @param {string} password - User's password for key derivation
 * @returns {Promise<string>} The decrypted plaintext
 */
async function decryptDiaryEntry(ciphertext, password) {
  const encoder = new TextEncoder();
  const decoder = new TextDecoder();
  
  // Decode base64
  const combined = Uint8Array.from(atob(ciphertext), c => c.charCodeAt(0));
  
  // Extract IV and ciphertext
  const iv = combined.slice(0, 12);
  const data = combined.slice(12);
  
  // Derive key (same as encryption)
  const keyMaterial = await window.crypto.subtle.importKey(
    'raw',
    encoder.encode(password),
    'PBKDF2',
    false,
    ['deriveBits', 'deriveKey']
  );
  
  const key = await window.crypto.subtle.deriveKey(
    {
      name: 'PBKDF2',
      salt: encoder.encode('survivor-shield-salt'),
      iterations: 100000,
      hash: 'SHA-256'
    },
    keyMaterial,
    { name: 'AES-GCM', length: 256 },
    false,
    ['decrypt']
  );
  
  // Decrypt the data
  const plaintext = await window.crypto.subtle.decrypt(
    { name: 'AES-GCM', iv: iv },
    key,
    data
  );
  
  return decoder.decode(plaintext);
}
```

#### Usage Example

```javascript
// Encrypting before sending to server
const diaryText = "My private thoughts...";
const userPassword = "user-password-123";

const encrypted = await encryptDiaryEntry(diaryText, userPassword);

// Send to server
await fetch('/api/diary/', {
  method: 'POST',
  headers: {
    'Content-Type': 'application/json',
    'Authorization': `Bearer ${accessToken}`
  },
  body: JSON.stringify({ ciphertext: encrypted })
});

// Decrypting after receiving from server
const response = await fetch('/api/diary/123/', {
  headers: { 'Authorization': `Bearer ${accessToken}` }
});
const data = await response.json();

const decrypted = await decryptDiaryEntry(data.ciphertext, userPassword);
console.log(decrypted); // "My private thoughts..."
```

#### Client-Side Encryption Details

- **Algorithm**: AES-GCM (Galois/Counter Mode)
- **Key Size**: 256 bits
- **Key Derivation**: PBKDF2 with SHA-256
- **Iterations**: 100,000 (adjust based on performance requirements)
- **IV Size**: 12 bytes (96 bits) - randomly generated for each encryption
- **Salt**: Should be unique per user in production (use user ID or email)

### Server-Side Encryption (For Searchable/Processable Data)

Server-side encryption is useful when you need to search or process encrypted data on the server. The server has access to plaintext during processing but data is encrypted at rest.

#### Python Encryption Utility

The backend provides encryption utilities using PyNaCl (libsodium):

```python
from survivorshield.encryption import encrypt_field, decrypt_field

# Encrypt a field
plaintext = "Sensitive information"
ciphertext = encrypt_field(plaintext)

# Decrypt a field
decrypted = decrypt_field(ciphertext)
```

#### Using EncryptedTextField in Models

```python
from django.db import models
from survivorshield.encryption import EncryptedTextField

class MyModel(models.Model):
    # Store encrypted data in this field
    _encrypted_data = models.TextField()
    
    # Transparent encryption/decryption
    data = EncryptedTextField('_encrypted_data')

# Usage
obj = MyModel()
obj.data = "Sensitive information"  # Automatically encrypted
obj.save()

# Retrieval
print(obj.data)  # Automatically decrypted: "Sensitive information"
```

#### Server-Side Encryption Details

- **Algorithm**: XSalsa20-Poly1305 (via NaCl SecretBox)
- **Key Size**: 256 bits (32 bytes)
- **Key Source**: `ENCRYPTION_KEY` environment variable
- **Nonce**: Automatically generated and prepended to ciphertext

#### Generating an Encryption Key

Generate a secure encryption key for the `ENCRYPTION_KEY` environment variable:

```bash
python -c "import secrets; print(secrets.token_urlsafe(32))"
```

Add the generated key to your `.env` file:

```
ENCRYPTION_KEY=your-generated-key-here
```

### Encryption Tradeoffs

#### Client-Side Encryption

**Advantages:**
- ✅ Server never has access to plaintext
- ✅ Maximum privacy for users
- ✅ No server-side key management
- ✅ User controls their encryption keys

**Disadvantages:**
- ❌ Cannot search encrypted content on server
- ❌ Password loss = permanent data loss
- ❌ More complex frontend implementation
- ❌ Cannot perform server-side analytics

**Best For:** Diary entries, personal notes, highly sensitive data

#### Server-Side Encryption

**Advantages:**
- ✅ Can search and filter encrypted content
- ✅ Simpler frontend implementation
- ✅ Password recovery possible
- ✅ Can perform server-side processing

**Disadvantages:**
- ❌ Server has access to plaintext during processing
- ❌ Key management complexity
- ❌ Keys must be secured in environment
- ❌ Vulnerable to server compromise

**Best For:** Searchable data, metadata, data requiring server-side processing

### Security Best Practices

1. **Use Client-Side Encryption for Maximum Privacy**: For highly sensitive data like diary entries, always use client-side encryption
2. **Secure Key Storage**: Never commit encryption keys to version control
3. **Rotate Keys Regularly**: Implement key rotation for server-side encryption
4. **Use Strong Passwords**: Client-side encryption security depends on password strength
5. **Unique Salts**: Use unique salts per user for key derivation
6. **HTTPS Only**: Always use HTTPS to prevent man-in-the-middle attacks
7. **Key Derivation**: Use sufficient PBKDF2 iterations (100,000+) for key derivation

## Deployment

### Production Deployment Checklist

Before deploying to production, ensure you complete the following steps:

#### Security Configuration

- [ ] Set `DEBUG=False` in environment variables
- [ ] Generate and set a strong `SECRET_KEY` (minimum 50 characters)
- [ ] Generate and set a secure `ENCRYPTION_KEY`
- [ ] Configure `ALLOWED_HOSTS` with your production domain(s)
- [ ] Set up HTTPS/SSL certificates (required for production)
- [ ] Configure `CORS_ALLOWED_ORIGINS` with your frontend URL(s)
- [ ] Review and restrict database access
- [ ] Enable rate limiting on all endpoints
- [ ] Set up firewall rules to restrict database access

#### Database & Storage

- [ ] Set up PostgreSQL database with backups
- [ ] Configure automated database backups
- [ ] Set up file storage (local or cloud storage like S3)
- [ ] Configure Redis for caching and rate limiting (recommended)
- [ ] Test database connection and migrations

#### Monitoring & Logging

- [ ] Configure log aggregation (e.g., ELK stack, CloudWatch)
- [ ] Set up application monitoring (e.g., Sentry, New Relic)
- [ ] Configure alerts for errors and performance issues
- [ ] Set up uptime monitoring
- [ ] Review and configure log levels appropriately

#### API & External Services

- [ ] If using live AI mode, set `OPENAI_API_KEY`
- [ ] Test all API endpoints in staging environment
- [ ] Verify OpenAPI documentation is accessible
- [ ] Update Postman collection with production URLs
- [ ] Test file upload functionality with production storage

#### Performance & Scaling

- [ ] Configure database connection pooling (pgbouncer recommended)
- [ ] Set up CDN for static files
- [ ] Configure load balancer if using multiple instances
- [ ] Test application under expected load
- [ ] Optimize database queries and add indexes as needed

#### Documentation & Handoff

- [ ] Update API documentation with production URLs
- [ ] Provide frontend team with production API endpoints
- [ ] Document any environment-specific configuration
- [ ] Create runbook for common operations
- [ ] Tag release version in git

### Docker Production Deployment

For production deployment with Docker:

1. **Build production image**:
```bash
docker build -t survivorshield-backend:latest -f backend/Dockerfile backend/
```

2. **Run with docker-compose** (update docker-compose.yml for production):
```bash
docker-compose -f docker-compose.prod.yml up -d
```

3. **Run migrations**:
```bash
docker-compose exec web python manage.py migrate
```

4. **Create superuser**:
```bash
docker-compose exec web python manage.py createsuperuser
```

5. **Collect static files**:
```bash
docker-compose exec web python manage.py collectstatic --noinput
```

### Environment-Specific Configuration

Create separate environment files for different environments:

- `.env.development` - Local development
- `.env.staging` - Staging environment
- `.env.production` - Production environment

Load the appropriate file based on your deployment environment.

### Health Checks

The application provides a health check endpoint:

- `GET /api/health/` - Returns 200 OK if the application is running

Use this endpoint for:
- Load balancer health checks
- Container orchestration health probes
- Uptime monitoring

### Backup Strategy

Implement a comprehensive backup strategy:

1. **Database Backups**:
   - Daily automated backups
   - Retain backups for at least 30 days
   - Test restore procedures regularly

2. **File Storage Backups**:
   - Backup uploaded files (reports attachments)
   - Use versioned storage if available

3. **Configuration Backups**:
   - Keep environment configurations in secure storage
   - Version control all infrastructure code

### Scaling Considerations

The application is designed for horizontal scaling:

- **Stateless Design**: JWT authentication allows multiple app instances
- **Database Connection Pooling**: Use pgbouncer for efficient connection management
- **Caching**: Redis for session storage and rate limiting
- **File Storage**: Use cloud storage (S3, GCS) for shared file access
- **Load Balancing**: Distribute traffic across multiple app instances

## Security Considerations

### Application Security

- ✅ Always use strong `SECRET_KEY` in production (min 50 characters)
- ✅ Set `DEBUG=False` in production
- ✅ Configure `ALLOWED_HOSTS` appropriately
- ✅ Use HTTPS in production (required)
- ✅ Rotate API keys regularly
- ✅ Review CORS settings for production frontend URLs
- ✅ Enable rate limiting on all endpoints in production
- ✅ Generate and secure `ENCRYPTION_KEY` for server-side encryption
- ✅ Use client-side encryption for maximum privacy on sensitive data

### Data Privacy

- ✅ Client-side encryption for diary entries (server never sees plaintext)
- ✅ Anonymous reporting supported (no user association required)
- ✅ Admin access logged for audit trail
- ✅ Sensitive fields encrypted at rest using PyNaCl
- ✅ File uploads validated for size and MIME type
- ✅ Files stored with UUID names to prevent path traversal

### Authentication & Authorization

- ✅ Passwords hashed using Django's PBKDF2 with SHA256
- ✅ JWT tokens with short expiration (access: 15min, refresh: 7 days)
- ✅ Token secret key stored in environment variable
- ✅ Permission checks on all protected endpoints
- ✅ User ownership enforced for diary entries and safety plans

### API Security

- ✅ Rate limiting on AI endpoints (10 req/min)
- ✅ CORS configured for specific frontend origins
- ✅ CSRF protection enabled for session-based requests
- ✅ SQL injection prevented by Django ORM
- ✅ XSS prevention through DRF serialization
- ✅ File upload validation (size, MIME type)

## Contributing

We welcome contributions! Please see [CONTRIBUTING.md](CONTRIBUTING.md) for:

- Development workflow
- Branch naming conventions
- Pull request requirements
- Code style guidelines
- Testing requirements

## Changelog

See [CHANGELOG.md](CHANGELOG.md) for a list of changes in each version.

## Breaking Changes

See [BREAKING_CHANGES.md](BREAKING_CHANGES.md) for documentation of breaking changes and migration guides.

## License

[Add your license here]

## Support

For issues and questions:

- 🐛 **Bug Reports**: Open an issue on GitHub
- 💡 **Feature Requests**: Open an issue with the "enhancement" label
- 📖 **Documentation**: Check the `/docs` directory
- 💬 **Questions**: Open a discussion on GitHub

## Project Status

Current Version: See [version.txt](version.txt)

The project is actively maintained and follows semantic versioning.
