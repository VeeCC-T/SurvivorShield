# Design Document

## Overview

SurvivorShield is a Django REST Framework (DRF) based API that provides secure, privacy-focused services for survivors of trauma. The system architecture emphasizes:

- **Privacy by Design**: Client-side encryption for sensitive data, anonymous reporting capabilities
- **Security**: JWT authentication, field-level encryption, file upload validation
- **Developer Experience**: Comprehensive OpenAPI documentation, Postman collections, Docker containerization
- **Trauma-Informed AI**: Mock and live AI chat modes with carefully crafted prompts
- **Scalability**: Stateless authentication, PostgreSQL database, containerized deployment

The backend serves as a complete API layer that frontend applications can integrate with, providing both mock and production-ready endpoints.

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

### Technology Stack

- **Framework**: Django 4.2+ with Django REST Framework 3.14+
- **Database**: PostgreSQL 15+
- **Authentication**: djangorestframework-simplejwt
- **Encryption**: PyNaCl (libsodium) for field-level encryption
- **API Documentation**: drf-spectacular for OpenAPI 3.0
- **Testing**: pytest, pytest-django, pytest-cov
- **Containerization**: Docker, docker-compose
- **CI/CD**: GitHub Actions
- **AI Integration**: OpenAI Python SDK (optional)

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

## Components and Interfaces

### 1. Authentication Module

**Purpose**: Handle user registration, login, and JWT token management.

**Endpoints**:
- `POST /api/auth/signup/` - User registration
- `POST /api/auth/login/` - User login
- `POST /api/auth/token/refresh/` - Refresh access token
- `POST /api/auth/passwordless/` - Optional passwordless authentication

**Key Classes**:
- `SignupSerializer`: Validates email, password strength (min 8 chars)
- `LoginSerializer`: Validates credentials
- `CustomUser`: Extends Django AbstractUser

**Security Considerations**:
- Passwords hashed using Django's default PBKDF2
- JWT tokens with configurable expiration (access: 15min, refresh: 7 days)
- Email uniqueness enforced at database level

### 2. Report Module

**Purpose**: Handle anonymous and authenticated incident reporting with file attachments.

**Endpoints**:
- `POST /api/reports/` - Create report (anonymous or authenticated)
- `GET /api/reports/{id}/` - Retrieve report (admin only)
- `GET /api/reports/` - List reports (admin only)

**Key Classes**:
- `Report` model: Stores incident data
- `ReportSerializer`: Validates title, description, attachments
- `ReportViewSet`: Handles CRUD operations with permission checks

**File Upload Handling**:
- Max file size: 10MB per file
- Allowed MIME types: image/*, application/pdf, application/msword, application/vnd.openxmlformats-officedocument.*
- Files stored with UUID-based names to prevent path traversal
- Storage path: `media/reports/{year}/{month}/{uuid}.{ext}`

### 3. Resource Module

**Purpose**: Manage support resources with geolocation capabilities.

**Endpoints**:
- `GET /api/resources/` - List resources with optional geo-filtering
- `POST /api/resources/` - Create resource (admin only)
- `GET /api/resources/{id}/` - Retrieve resource details
- `PUT/PATCH /api/resources/{id}/` - Update resource (admin only)

**Key Classes**:
- `Resource` model: Stores resource information with lat/lng
- `ResourceSerializer`: Validates resource data
- `ResourceViewSet`: Implements geo-filtering logic

**Geo-Filtering Algorithm**:
- Uses Haversine formula for distance calculation
- Query parameters: `lat`, `lng`, `radius` (in km, default: 50)
- Returns resources ordered by distance when location provided

### 4. Diary Module

**Purpose**: Store encrypted diary entries with client-side encryption.

**Endpoints**:
- `POST /api/diary/` - Create diary entry
- `GET /api/diary/` - List user's diary entries
- `GET /api/diary/{id}/` - Retrieve specific entry
- `DELETE /api/diary/{id}/` - Delete entry

**Key Classes**:
- `DiaryEntry` model: Stores ciphertext and metadata
- `DiaryEntrySerializer`: Validates ciphertext format
- `DiaryEntryViewSet`: Enforces user ownership

**Encryption Approach**:
- **Client-side encryption** (recommended): Frontend encrypts before sending
- Ciphertext stored as TextField (base64-encoded)
- Server never has access to plaintext or encryption keys
- Metadata (created_at, user_id) stored unencrypted for querying

### 5. AI Chat Module

**Purpose**: Provide AI-powered support with trauma-informed responses.

**Endpoints**:
- `POST /api/ai/chat/` - Send message and receive response

**Key Classes**:
- `ChatSession` model: Stores conversation history
- `AIService`: Handles mock and live AI modes
- `ChatSerializer`: Validates message input

**AI Modes**:

**Mock Mode** (AI_MODE=mock):
- Returns predefined trauma-informed responses
- No external API calls
- Instant responses for development

**Live Mode** (AI_MODE=live):
- Requires OPENAI_API_KEY environment variable
- Uses GPT-3.5-turbo or GPT-4
- System prompt includes trauma-informed guidelines
- Timeout: 10 seconds

**Trauma-Informed Prompt Template**:
```
You are a supportive AI assistant for survivors of trauma. Your responses should be:
- Empathetic and non-judgmental
- Focused on safety and empowerment
- Respectful of the user's autonomy
- Informative about available resources
- Never providing medical or legal advice
- Encouraging professional help when appropriate
```

**Rate Limiting**:
- 10 requests per minute per user
- Implemented using Django cache framework with Redis backend

### 6. Safety Plan Module

**Purpose**: Store and manage personalized safety plans.

**Endpoints**:
- `POST /api/safetyplan/` - Create safety plan
- `GET /api/safetyplan/` - List user's safety plans
- `GET /api/safetyplan/{id}/` - Retrieve specific plan
- `PUT/PATCH /api/safetyplan/{id}/` - Update plan

**Key Classes**:
- `SafetyPlan` model: Stores plan as JSON
- `SafetyPlanSerializer`: Validates JSON structure
- `SafetyPlanViewSet`: Enforces user ownership

**Safety Plan JSON Structure**:
```json
{
  "emergency_contacts": [
    {"name": "string", "phone": "string", "relationship": "string"}
  ],
  "safe_places": ["string"],
  "warning_signs": ["string"],
  "coping_strategies": ["string"],
  "reasons_to_live": ["string"]
}
```

### 7. SOS Module

**Purpose**: Handle emergency alert triggers.

**Endpoints**:
- `POST /api/sos/` - Trigger SOS alert

**Key Classes**:
- `SOSLog` model: Logs SOS events
- `SOSSerializer`: Validates contact preferences
- `SOSService`: Handles alert logic (simulated in dev)

**SOS Request Format**:
```json
{
  "contact_preferences": {
    "call_emergency": true,
    "notify_contacts": ["contact_id_1", "contact_id_2"],
    "share_location": true
  },
  "location": {
    "lat": 0.0,
    "lng": 0.0
  }
}
```

### 8. Admin Panel

**Purpose**: Provide Django admin interface for report review and resource management.

**Features**:
- Custom admin for Report model with CSV export
- Custom admin for Resource model with bulk actions
- Read-only fields for sensitive data
- Filtering by date, status, category

**Admin Classes**:
- `ReportAdmin`: Custom list display, filters, CSV export action
- `ResourceAdmin`: Geo-location display, category filters

## Data Models

### User Model

```python
class User(AbstractUser):
    id = UUIDField(primary_key=True, default=uuid4)
    email = EmailField(unique=True)
    is_admin = BooleanField(default=False)
    created_at = DateTimeField(auto_now_add=True)
    
    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = []
```

### Report Model

```python
class Report(models.Model):
    id = UUIDField(primary_key=True, default=uuid4)
    user = ForeignKey(User, null=True, blank=True, on_delete=SET_NULL)
    title = CharField(max_length=255)
    description = TextField()
    attachments = JSONField(default=list)  # List of file paths
    location = CharField(max_length=255, null=True, blank=True)
    timestamp = DateTimeField(auto_now_add=True)
    tags = JSONField(default=list)
    reviewed_by = ForeignKey(User, null=True, related_name='reviewed_reports')
    created_at = DateTimeField(auto_now_add=True)
```

### Resource Model

```python
class Resource(models.Model):
    id = UUIDField(primary_key=True, default=uuid4)
    name = CharField(max_length=255)
    category = CharField(max_length=100)
    address = TextField()
    lat = DecimalField(max_digits=9, decimal_places=6, null=True)
    lng = DecimalField(max_digits=9, decimal_places=6, null=True)
    phone = CharField(max_length=20)
    website = URLField(blank=True)
    languages = JSONField(default=list)
    created_at = DateTimeField(auto_now_add=True)
```

### DiaryEntry Model

```python
class DiaryEntry(models.Model):
    id = UUIDField(primary_key=True, default=uuid4)
    user = ForeignKey(User, on_delete=CASCADE)
    ciphertext = TextField()  # Base64-encoded encrypted content
    metadata = JSONField(default=dict)  # Non-sensitive metadata
    created_at = DateTimeField(auto_now_add=True)
```

### SafetyPlan Model

```python
class SafetyPlan(models.Model):
    id = UUIDField(primary_key=True, default=uuid4)
    user = ForeignKey(User, on_delete=CASCADE)
    json_content = JSONField()
    created_at = DateTimeField(auto_now_add=True)
    updated_at = DateTimeField(auto_now=True)
```

### ChatSession Model

```python
class ChatSession(models.Model):
    id = UUIDField(primary_key=True, default=uuid4)
    user = ForeignKey(User, null=True, blank=True, on_delete=SET_NULL)
    messages = JSONField(default=list)  # [{role, content, timestamp}]
    created_at = DateTimeField(auto_now_add=True)
    updated_at = DateTimeField(auto_now=True)
```

### Database Indexes

- `User.email`: Unique index
- `Report.timestamp`: Index for chronological queries
- `Report.reviewed_by`: Foreign key index
- `Resource.category`: Index for filtering
- `Resource.lat, Resource.lng`: Composite index for geo-queries
- `DiaryEntry.user, DiaryEntry.created_at`: Composite index
- `SafetyPlan.user`: Foreign key index
- `ChatSession.user`: Foreign key index


## Correctness Properties

*A property is a characteristic or behavior that should hold true across all valid executions of a system—essentially, a formal statement about what the system should do. Properties serve as the bridge between human-readable specifications and machine-verifiable correctness guarantees.*

### Property 1: Successful signup returns JWT tokens

*For any* valid email and password combination (password >= 8 characters, unique email), submitting to /api/auth/signup/ should create a User record and return both access and refresh JWT tokens.

**Validates: Requirements 2.1, 2.4**

### Property 2: Duplicate email rejection

*For any* email that already exists in the system, attempting to create a new user with that email should be rejected with a 400 status code.

**Validates: Requirements 2.2**

### Property 3: Password validation

*For any* password string with length < 8 characters, attempting to sign up should be rejected with validation errors.

**Validates: Requirements 2.3**

### Property 4: Login returns tokens for valid credentials

*For any* existing user with valid credentials, submitting to /api/auth/login/ should return JWT access and refresh tokens.

**Validates: Requirements 2.5**

### Property 5: Valid JWT authenticates requests

*For any* valid, non-expired JWT token, including it in the Authorization header should successfully authenticate the request.

**Validates: Requirements 3.1**

### Property 6: Expired JWT rejection

*For any* expired JWT token, including it in the Authorization header should result in a 401 status code.

**Validates: Requirements 3.2**

### Property 7: Token refresh generates new access token

*For any* valid refresh token, submitting to /api/auth/token/refresh/ should return a new access token.

**Validates: Requirements 3.3**

### Property 8: Malformed JWT rejection

*For any* malformed JWT token (invalid signature, corrupted payload), including it in the Authorization header should result in a 401 status code.

**Validates: Requirements 3.4**

### Property 9: Anonymous reports have null user field

*For any* report submitted without authentication, the created Report record should have the user field set to null.

**Validates: Requirements 4.1**

### Property 10: Report requires title and description

*For any* report submission missing either title or description field, the request should be rejected with validation errors.

**Validates: Requirements 4.2**

### Property 11: Location field is optional

*For any* report submission, the location field can be included or omitted, and both should be accepted.

**Validates: Requirements 4.3**

### Property 12: File size validation

*For any* file attachment exceeding 10MB, the upload should be rejected with validation errors.

**Validates: Requirements 4.4**

### Property 13: MIME type validation

*For any* file attachment with a MIME type not in the allowed list (image/*, application/pdf, application/msword, application/vnd.openxmlformats-officedocument.*), the upload should be rejected with validation errors.

**Validates: Requirements 4.5**

### Property 14: Report creation generates timestamp and ID

*For any* successfully created report, the record should have a unique identifier and a created_at timestamp.

**Validates: Requirements 4.6**

### Property 15: Admin review updates reviewed_by field

*For any* report marked as reviewed by an admin, the reviewed_by field should be updated with that admin's identifier.

**Validates: Requirements 5.4**

### Property 16: Non-admin report access denied

*For any* non-admin user attempting to access GET /api/reports/{id}/, the request should be rejected with a 403 status code.

**Validates: Requirements 5.5**

### Property 17: Geo-filtered resources ordered by distance

*For any* GET /api/resources/ request with latitude and longitude parameters, the returned resources should be ordered by distance from the provided location (nearest first).

**Validates: Requirements 6.1**

### Property 18: Category filtering returns matching resources

*For any* category filter parameter, GET /api/resources/ should return only resources where the category field matches the filter value.

**Validates: Requirements 6.3**

### Property 19: Resource response includes required fields

*For any* resource returned by the API, the response should include name, category, address, phone, website, and languages fields.

**Validates: Requirements 6.4**

### Property 20: Admin can create resources

*For any* admin user submitting valid resource data to POST /api/resources/, a new Resource record should be created.

**Validates: Requirements 6.5**

### Property 21: Diary ciphertext round-trip

*For any* ciphertext submitted to POST /api/diary/, retrieving that diary entry via GET /api/diary/{id}/ should return the exact same ciphertext without modification.

**Validates: Requirements 7.1, 7.2**

### Property 22: Unauthenticated diary access denied

*For any* diary endpoint request without authentication, the request should be rejected with a 401 status code.

**Validates: Requirements 7.3**

### Property 23: Cross-user diary access denied

*For any* user attempting to access another user's diary entry, the request should be rejected with a 403 status code.

**Validates: Requirements 7.4**

### Property 24: Diary entry includes metadata

*For any* created diary entry, the record should include metadata with at least a created_at timestamp.

**Validates: Requirements 7.5**

### Property 25: Server-side encryption uses environment keys

*For any* field configured for server-side encryption, the encrypted value stored in the database should not match the plaintext, and decryption should use keys from environment variables.

**Validates: Requirements 8.4**

### Property 26: Mock AI mode returns without external calls

*For any* message submitted to POST /api/ai/chat/ when AI_MODE=mock, the system should return a response without making external API calls.

**Validates: Requirements 9.2**

### Property 27: AI responses include trauma-informed prompts

*For any* AI chat request, the system message sent to the AI provider should include trauma-informed prompt templates.

**Validates: Requirements 9.4**

### Property 28: Chat messages stored as JSON

*For any* chat session, the messages field should be stored as valid JSON containing role, content, and timestamp for each message.

**Validates: Requirements 9.6**

### Property 29: Safety plan creation stores JSON

*For any* valid safety plan content submitted to POST /api/safetyplan/, the system should create a SafetyPlan record with content stored as valid JSON.

**Validates: Requirements 10.1, 10.2**

### Property 30: Safety plans isolated by user

*For any* user requesting their safety plans, the response should include only SafetyPlan records where the user field matches the authenticated user.

**Validates: Requirements 10.3**

### Property 31: Unauthenticated safety plan access denied

*For any* safety plan endpoint request without authentication, the request should be rejected with a 401 status code.

**Validates: Requirements 10.4**

### Property 32: SOS requests return success

*For any* valid SOS request submitted to POST /api/sos/, the system should accept the request and return a success response.

**Validates: Requirements 11.1**

### Property 33: SOS requests are logged

*For any* SOS request received, the system should create a log entry with timestamp and user identifier.

**Validates: Requirements 11.2**

### Property 34: SOS contact data validation

*For any* SOS request with contact preferences, the system should validate that the contact data follows the expected format (call_emergency boolean, notify_contacts array, share_location boolean).

**Validates: Requirements 11.3**

## Error Handling

### Error Response Format

All API errors follow a consistent JSON structure:

```json
{
  "error": {
    "code": "ERROR_CODE",
    "message": "Human-readable error message",
    "details": {
      "field_name": ["Specific validation error"]
    }
  }
}
```

### HTTP Status Codes

- **200 OK**: Successful GET, PUT, PATCH requests
- **201 Created**: Successful POST requests
- **204 No Content**: Successful DELETE requests
- **400 Bad Request**: Validation errors, malformed requests
- **401 Unauthorized**: Missing or invalid authentication
- **403 Forbidden**: Authenticated but insufficient permissions
- **404 Not Found**: Resource does not exist
- **429 Too Many Requests**: Rate limit exceeded
- **500 Internal Server Error**: Unexpected server errors

### Error Handling Strategies

1. **Validation Errors**: Return 400 with detailed field-level errors
2. **Authentication Errors**: Return 401 with clear message about token issues
3. **Authorization Errors**: Return 403 without leaking information about resource existence
4. **File Upload Errors**: Return 400 with specific file validation issues
5. **External API Errors**: Log error, return 500 with generic message (don't expose API keys or internal details)
6. **Database Errors**: Log error, return 500 with generic message
7. **Rate Limiting**: Return 429 with Retry-After header

### Logging Strategy

- **INFO**: Successful requests, startup/shutdown events
- **WARNING**: Rate limit hits, failed login attempts, validation errors
- **ERROR**: External API failures, database errors, unexpected exceptions
- **CRITICAL**: Security incidents, data corruption

Sensitive data (passwords, tokens, ciphertext) must never be logged.

## Testing Strategy

### Unit Testing

Unit tests verify specific functionality of individual components using pytest and pytest-django.

**Test Coverage Areas**:

1. **Model Tests**:
   - Field validation (email format, password length)
   - Model methods and properties
   - Database constraints (unique email, foreign keys)
   - Default values and auto-generated fields

2. **Serializer Tests**:
   - Input validation (required fields, format validation)
   - Data transformation (password hashing, JSON parsing)
   - Error message formatting

3. **View Tests**:
   - Endpoint accessibility (correct HTTP methods)
   - Authentication requirements
   - Permission checks (admin-only endpoints)
   - Response format and status codes

4. **Service Tests**:
   - AI service mock mode responses
   - Geo-distance calculations
   - File upload validation
   - Encryption/decryption helpers

**Example Unit Tests**:

```python
# Test password validation
def test_short_password_rejected():
    serializer = SignupSerializer(data={
        'email': 'test@example.com',
        'password': 'short'
    })
    assert not serializer.is_valid()
    assert 'password' in serializer.errors

# Test anonymous report creation
def test_anonymous_report_has_null_user():
    report = Report.objects.create(
        title='Test Report',
        description='Test Description'
    )
    assert report.user is None
```

### Property-Based Testing

Property-based tests verify universal properties that should hold across all inputs using Hypothesis (Python PBT library).

**Property Testing Library**: Hypothesis 6.x

**Configuration**: Each property test should run a minimum of 100 iterations.

**Test Coverage Areas**:

1. **Authentication Properties**:
   - Valid credentials always return tokens
   - Invalid tokens always rejected
   - Token refresh always generates new access token

2. **Authorization Properties**:
   - Unauthenticated requests to protected endpoints always return 401
   - Cross-user access always denied with 403

3. **Data Integrity Properties**:
   - Diary ciphertext round-trip preserves exact content
   - Report creation always generates unique ID and timestamp
   - Safety plans always isolated by user

4. **Validation Properties**:
   - File size validation consistent across all file types
   - MIME type validation consistent across all uploads
   - Required fields always enforced

5. **Geo-Filtering Properties**:
   - Distance ordering always correct for any lat/lng
   - Category filtering always returns only matching resources

**Example Property Tests**:

```python
from hypothesis import given, strategies as st

# **Feature: survivor-shield-backend, Property 21: Diary ciphertext round-trip**
@given(ciphertext=st.text(min_size=1))
def test_diary_ciphertext_roundtrip(authenticated_client, ciphertext):
    """For any ciphertext, storing and retrieving should return exact same value"""
    # Create diary entry
    response = authenticated_client.post('/api/diary/', {
        'ciphertext': ciphertext
    })
    assert response.status_code == 201
    entry_id = response.json()['id']
    
    # Retrieve diary entry
    response = authenticated_client.get(f'/api/diary/{entry_id}/')
    assert response.status_code == 200
    assert response.json()['ciphertext'] == ciphertext

# **Feature: survivor-shield-backend, Property 17: Geo-filtered resources ordered by distance**
@given(
    lat=st.floats(min_value=-90, max_value=90),
    lng=st.floats(min_value=-180, max_value=180)
)
def test_resources_ordered_by_distance(client, lat, lng, sample_resources):
    """For any location, resources should be ordered by distance"""
    response = client.get(f'/api/resources/?lat={lat}&lng={lng}')
    assert response.status_code == 200
    
    resources = response.json()['results']
    distances = [r['distance'] for r in resources]
    
    # Verify distances are in ascending order
    assert distances == sorted(distances)
```

### Integration Testing

Integration tests verify end-to-end workflows:

1. **User Registration → Login → Protected Resource Access**
2. **Anonymous Report Submission → Admin Review → CSV Export**
3. **Resource Creation → Geo-Filtered Search**
4. **Diary Entry Creation → Retrieval → Deletion**
5. **AI Chat Session → Multiple Messages → Session Retrieval**

### Test Execution

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=. --cov-report=html

# Run only property tests
pytest -m property

# Run only unit tests
pytest -m unit

# Run specific test file
pytest tests/test_auth.py
```

### CI/CD Testing

GitHub Actions workflow runs on every pull request:

1. Lint code (flake8, black)
2. Run all tests with coverage
3. Verify coverage >= 70%
4. Build Docker image
5. Run security checks (bandit)

Tests must pass before PR can be merged.

## Security Considerations

### Authentication Security

- Passwords hashed using PBKDF2 with SHA256 (Django default)
- JWT tokens signed with HS256 algorithm
- Access tokens expire after 15 minutes
- Refresh tokens expire after 7 days
- Token secret key stored in environment variable (min 50 characters)

### Data Privacy

- Client-side encryption for diary entries (server never sees plaintext)
- Anonymous reporting supported (no user association required)
- Admin access logged for audit trail
- Sensitive fields encrypted at rest using PyNaCl

### File Upload Security

- File size limits enforced (10MB per file)
- MIME type validation (whitelist approach)
- Files stored with UUID names (prevent path traversal)
- Files stored outside web root
- Virus scanning recommended for production (not implemented in MVP)

### API Security

- Rate limiting on AI endpoints (10 req/min)
- CORS configured for specific frontend origins
- CSRF protection enabled for session-based requests
- SQL injection prevented by Django ORM
- XSS prevention through DRF serialization

### Environment Variables

Sensitive configuration stored in environment variables:

- `SECRET_KEY`: Django secret key
- `DATABASE_URL`: PostgreSQL connection string
- `OPENAI_API_KEY`: OpenAI API key (optional)
- `ENCRYPTION_KEY`: Field-level encryption key
- `ALLOWED_HOSTS`: Comma-separated list of allowed hosts
- `CORS_ALLOWED_ORIGINS`: Comma-separated list of frontend URLs

## Deployment Considerations

### Docker Deployment

```yaml
# docker-compose.yml structure
services:
  web:
    build: .
    ports:
      - "8000:8000"
    environment:
      - DATABASE_URL=postgresql://user:pass@db:5432/survivorshield
    depends_on:
      - db
  
  db:
    image: postgres:15
    volumes:
      - postgres_data:/var/lib/postgresql/data
```

### Production Checklist

- [ ] Set DEBUG=False
- [ ] Configure ALLOWED_HOSTS
- [ ] Use strong SECRET_KEY (50+ characters)
- [ ] Enable HTTPS only
- [ ] Configure CORS for production frontend
- [ ] Set up database backups
- [ ] Configure log aggregation
- [ ] Set up monitoring and alerts
- [ ] Review and rotate API keys
- [ ] Enable rate limiting on all endpoints
- [ ] Configure CDN for static files
- [ ] Set up SSL certificates

### Scaling Considerations

- Stateless design allows horizontal scaling
- Database connection pooling (pgbouncer)
- Redis for caching and rate limiting
- CDN for media files
- Load balancer for multiple app instances

## API Documentation

### OpenAPI Specification

Generated automatically using drf-spectacular:

- Endpoint descriptions
- Request/response schemas
- Authentication requirements
- Example requests and responses
- Error response formats

Accessible at `/swagger/` and `/redoc/` when server is running.

### Postman Collection

Included in repository at `docs/postman_collection.json`:

- Pre-configured requests for all endpoints
- Environment variables for base URL and tokens
- Example request bodies
- Expected response examples
- Test scripts for common assertions

### Client-Side Encryption Helper

JavaScript snippet for encrypting diary entries before transmission:

```javascript
// Using Web Crypto API
async function encryptDiaryEntry(plaintext, password) {
  const encoder = new TextEncoder();
  const data = encoder.encode(plaintext);
  
  // Derive key from password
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
      salt: encoder.encode('survivor-shield-salt'), // Use unique salt per user
      iterations: 100000,
      hash: 'SHA-256'
    },
    keyMaterial,
    { name: 'AES-GCM', length: 256 },
    false,
    ['encrypt']
  );
  
  // Generate IV
  const iv = window.crypto.getRandomValues(new Uint8Array(12));
  
  // Encrypt
  const ciphertext = await window.crypto.subtle.encrypt(
    { name: 'AES-GCM', iv: iv },
    key,
    data
  );
  
  // Combine IV and ciphertext, encode as base64
  const combined = new Uint8Array(iv.length + ciphertext.byteLength);
  combined.set(iv);
  combined.set(new Uint8Array(ciphertext), iv.length);
  
  return btoa(String.fromCharCode(...combined));
}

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
  
  // Decrypt
  const plaintext = await window.crypto.subtle.decrypt(
    { name: 'AES-GCM', iv: iv },
    key,
    data
  );
  
  return decoder.decode(plaintext);
}
```

**Encryption Tradeoffs**:

**Client-Side Encryption** (Recommended for Diary):
- ✅ Server never has access to plaintext
- ✅ Maximum privacy for users
- ✅ No server-side key management
- ❌ Cannot search encrypted content
- ❌ Password loss = data loss
- ❌ More complex frontend implementation

**Server-Side Encryption** (For Other Sensitive Fields):
- ✅ Can search encrypted content
- ✅ Simpler frontend implementation
- ✅ Password recovery possible
- ❌ Server has access to plaintext (during processing)
- ❌ Key management complexity
- ❌ Keys must be secured in environment

## Mock Server for Frontend Development

### Mock Mode Configuration

Set `AI_MODE=mock` in environment to enable mock responses without external API calls.

### Predictable Mock Responses

Mock responses are deterministic based on message content:

- Messages containing "help" → Resource suggestions
- Messages containing "emergency" → Crisis hotline information
- Messages containing "safe" → Safety planning guidance
- Default → Empathetic acknowledgment

### Mock Server URL

When running locally: `http://localhost:8000/api/`

All endpoints return realistic data structures matching production API.

## Version Control and Breaking Changes

### Semantic Versioning

API versions follow semantic versioning: `MAJOR.MINOR.PATCH`

- **MAJOR**: Breaking changes (incompatible API changes)
- **MINOR**: New features (backward-compatible)
- **PATCH**: Bug fixes (backward-compatible)

### Breaking Change Policy

Breaking changes require:

1. Version bump in `version.txt`
2. Git tag: `v{MAJOR}.{MINOR}.{PATCH}`
3. Entry in `BREAKING_CHANGES.md` with:
   - What changed
   - Why it changed
   - Migration guide
   - Affected endpoints
4. Deprecation notice in previous version (when possible)
5. Update to OpenAPI specification

### API Versioning Strategy

Current approach: URL versioning (`/api/v1/`, `/api/v2/`)

Future versions maintain backward compatibility for at least 6 months.
