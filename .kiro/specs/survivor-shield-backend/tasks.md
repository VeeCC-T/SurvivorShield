# Implementation Plan

- [x] 1. Set up project structure and containerization





  - Create Django project with DRF in `/backend` directory
  - Create Dockerfile with Python 3.11, Django 4.2+, DRF 3.14+
  - Create docker-compose.yml with web and PostgreSQL services
  - Create .env.example with all required environment variables
  - Create Makefile or scripts for common tasks (migrate, seed, test)
  - Set up .gitignore for Python/Django projects
  - _Requirements: 1.1, 1.2, 1.3_

- [x] 2. Configure Django settings and dependencies





  - Install core dependencies: Django, DRF, psycopg2, djangorestframework-simplejwt
  - Install encryption: PyNaCl
  - Install documentation: drf-spectacular
  - Install testing: pytest, pytest-django, pytest-cov, hypothesis
  - Configure settings.py for PostgreSQL, JWT, CORS, static files
  - Configure logging with appropriate levels
  - _Requirements: 1.3, 12.5_

- [x] 3. Implement User model and authentication





  - [x] 3.1 Create custom User model extending AbstractUser


    - Add id (UUID), email (unique), is_admin, created_at fields
    - Set USERNAME_FIELD to email
    - Create and run migrations
    - _Requirements: 2.1_

  - [x] 3.2 Write property test for User model







    - **Property 1: Successful signup returns JWT tokens**
    - **Validates: Requirements 2.1, 2.4**

  - [x] 3.3 Write property test for duplicate email





    - **Property 2: Duplicate email rejection**
    - **Validates: Requirements 2.2**

  - [x] 3.4 Write property test for password validation







    - **Property 3: Password validation**
    - **Validates: Requirements 2.3**

- [x] 4. Implement authentication endpoints




  - [x] 4.1 Create SignupSerializer with email and password validation


    - Validate email format
    - Validate password length >= 8 characters
    - Hash password before saving
    - _Requirements: 2.1, 2.2, 2.3_

  - [x] 4.2 Create signup view (POST /api/auth/signup/)


    - Return JWT access and refresh tokens on success
    - Return 400 with validation errors on failure
    - _Requirements: 2.1, 2.4_

  - [x] 4.3 Create login view (POST /api/auth/login/)

    - Validate credentials
    - Return JWT tokens on success
    - _Requirements: 2.5_

  - [x] 4.4 Write property test for login






    - **Property 4: Login returns tokens for valid credentials**
    - **Validates: Requirements 2.5**

  - [x] 4.5 Configure JWT settings

    - Set access token lifetime to 15 minutes
    - Set refresh token lifetime to 7 days
    - Configure token refresh endpoint
    - _Requirements: 3.3_

  - [x] 4.6 Write property tests for JWT validation






    - **Property 5: Valid JWT authenticates requests**
    - **Property 6: Expired JWT rejection**
    - **Property 7: Token refresh generates new access token**
    - **Property 8: Malformed JWT rejection**
    - **Validates: Requirements 3.1, 3.2, 3.3, 3.4**

- [x] 5. Checkpoint - Ensure all tests pass






  - Ensure all tests pass, ask the user if questions arise.

- [x] 6. Implement Report model and endpoints





  - [x] 6.1 Create Report model


    - Add fields: id (UUID), user (nullable FK), title, description, attachments (JSON), location (nullable), timestamp, tags (JSON), reviewed_by (nullable FK)
    - Create indexes on timestamp and reviewed_by
    - Create and run migrations
    - _Requirements: 4.1, 4.2, 4.3, 4.6_

  - [x] 6.2 Implement file upload handling


    - Create file upload validator for size (max 10MB)
    - Create MIME type validator (images, PDFs, documents)
    - Implement secure file storage with UUID-based names
    - Store file paths in attachments JSON field
    - _Requirements: 4.4, 4.5_

  - [x] 6.3 Write property tests for file validation






    - **Property 12: File size validation**
    - **Property 13: MIME type validation**
    - **Validates: Requirements 4.4, 4.5**

  - [x] 6.4 Create ReportSerializer


    - Validate required fields (title, description)
    - Handle optional fields (location, attachments)
    - Handle file uploads
    - _Requirements: 4.2, 4.3_

  - [x] 6.5 Create ReportViewSet


    - POST /api/reports/ - Allow anonymous and authenticated users
    - GET /api/reports/ - Admin only
    - GET /api/reports/{id}/ - Admin only
    - Implement permission classes for admin-only endpoints
    - _Requirements: 4.1, 5.5_

  - [x] 6.6 Write property tests for Report creation
















    - **Property 9: Anonymous reports have null user field**
    - **Property 10: Report requires title and description**
    - **Property 11: Location field is optional**
    - **Property 14: Report creation generates timestamp and ID**
    - **Validates: Requirements 4.1, 4.2, 4.3, 4.6**

  - [x] 6.7 Write property test for admin authorization







    - **Property 16: Non-admin report access denied**
    - **Validates: Requirements 5.5**

- [x] 7. Implement Django admin for Reports





  - [x] 7.1 Create ReportAdmin class


    - Configure list display with title, timestamp, reviewed_by
    - Add filters for date and reviewed status
    - Add CSV export action
    - Make sensitive fields read-only
    - _Requirements: 5.1, 5.2, 5.3_


  - [x] 7.2 Implement reviewed_by update functionality

    - Allow admin to mark reports as reviewed
    - Update reviewed_by field with admin user
    - _Requirements: 5.4_

  - [x] 7.3 Write property test for admin review











    - **Property 15: Admin review updates reviewed_by field**
    - **Validates: Requirements 5.4**

- [x] 8. Checkpoint - Ensure all tests pass

























  - Ensure all tests pass, ask the user if questions arise.

- [x] 9. Implement Resource model and endpoints






  - [x] 9.1 Create Resource model

    - Add fields: id (UUID), name, category, address, lat, lng, phone, website, languages (JSON)
    - Create indexes on category and composite index on lat/lng
    - Create and run migrations
    - _Requirements: 6.4_


  - [x] 9.2 Create ResourceSerializer

    - Validate all required fields
    - Validate lat/lng ranges
    - Validate phone format
    - _Requirements: 6.4_

  - [x] 9.3 Implement geo-filtering logic


    - Create Haversine distance calculation function
    - Implement distance ordering in queryset
    - Add query parameters: lat, lng, radius (default 50km)
    - _Requirements: 6.1_

  - [x] 9.4 Write property test for geo-filtering






    - **Property 17: Geo-filtered resources ordered by distance**
    - **Validates: Requirements 6.1**

  - [x] 9.5 Create ResourceViewSet


    - GET /api/resources/ - Public access with optional geo-filtering
    - GET /api/resources/{id}/ - Public access
    - POST /api/resources/ - Admin only
    - PUT/PATCH /api/resources/{id}/ - Admin only
    - Implement category filtering
    - _Requirements: 6.2, 6.3, 6.5_

  - [x] 9.6 Write property tests for Resource endpoints






    - **Property 18: Category filtering returns matching resources**
    - **Property 19: Resource response includes required fields**
    - **Property 20: Admin can create resources**
    - **Validates: Requirements 6.3, 6.4, 6.5**

  - [x] 9.7 Create ResourceAdmin for Django admin




    - Configure list display and filters
    - Add bulk actions
    - _Requirements: 5.1_

- [x] 10. Implement DiaryEntry model and endpoints

  - [x] 10.1 Create DiaryEntry model


    - Add fields: id (UUID), user (FK), ciphertext (TextField), metadata (JSON), created_at
    - Create composite index on user and created_at
    - Create and run migrations
    - _Requirements: 7.1, 7.5_

  - [x] 10.2 Create DiaryEntrySerializer


    - Validate ciphertext is not empty
    - Validate ciphertext is base64-encoded
    - _Requirements: 7.1_


  - [x] 10.3 Create DiaryEntryViewSet

    - POST /api/diary/ - Authenticated users only
    - GET /api/diary/ - List user's own entries
    - GET /api/diary/{id}/ - Retrieve user's own entry
    - DELETE /api/diary/{id}/ - Delete user's own entry
    - Implement permission class to enforce user ownership
    - _Requirements: 7.1, 7.2, 7.3, 7.4_

  - [x] 10.4 Write property tests for Diary endpoints






    - **Property 21: Diary ciphertext round-trip**
    - **Property 22: Unauthenticated diary access denied**
    - **Property 23: Cross-user diary access denied**
    - **Property 24: Diary entry includes metadata**
    - **Validates: Requirements 7.1, 7.2, 7.3, 7.4, 7.5**


- [x] 11. Checkpoint - Ensure all tests pass


  - Ensure all tests pass, ask the user if questions arise.

- [x] 12. Implement AI Chat service and endpoints





  - [x] 12.1 Create ChatSession model


    - Add fields: id (UUID), user (nullable FK), messages (JSON), created_at, updated_at
    - Create index on user
    - Create and run migrations
    - _Requirements: 9.6_

  - [x] 12.2 Create AIService class


    - Implement mock mode with predefined trauma-informed responses
    - Implement live mode with OpenAI API integration
    - Add trauma-informed prompt template
    - Add 10-second timeout for API calls
    - _Requirements: 9.2, 9.3, 9.4_

  - [x] 12.3 Write property tests for AI service






    - **Property 26: Mock AI mode returns without external calls**
    - **Property 27: AI responses include trauma-informed prompts**
    - **Validates: Requirements 9.2, 9.4**

  - [x] 12.4 Implement rate limiting


    - Configure Django cache with Redis backend (optional)
    - Implement rate limiter: 10 requests per minute per user
    - Return 429 status when limit exceeded
    - _Requirements: 9.5_

  - [x] 12.5 Create ChatSerializer


    - Validate message field
    - Validate session_id (optional)
    - _Requirements: 9.1_

  - [x] 12.6 Create chat endpoint (POST /api/ai/chat/)


    - Accept message and optional session_id
    - Create or update ChatSession
    - Call AIService to get response
    - Store messages in ChatSession
    - Return response within 10 seconds
    - _Requirements: 9.1, 9.6_

  - [x] 12.7 Write property test for chat message storage






    - **Property 28: Chat messages stored as JSON**
    - **Validates: Requirements 9.6**

- [x] 13. Implement SafetyPlan model and endpoints





  - [x] 13.1 Create SafetyPlan model


    - Add fields: id (UUID), user (FK), json_content (JSON), created_at, updated_at
    - Create index on user
    - Create and run migrations
    - _Requirements: 10.1, 10.2_


  - [x] 13.2 Create SafetyPlanSerializer

    - Validate json_content structure
    - Validate required JSON fields (emergency_contacts, safe_places, etc.)
    - _Requirements: 10.2_


  - [x] 13.3 Create SafetyPlanViewSet

    - POST /api/safetyplan/ - Authenticated users only
    - GET /api/safetyplan/ - List user's own plans
    - GET /api/safetyplan/{id}/ - Retrieve user's own plan
    - PUT/PATCH /api/safetyplan/{id}/ - Update user's own plan
    - Implement permission class to enforce user ownership
    - _Requirements: 10.1, 10.3, 10.4_

  - [x] 13.4 Write property tests for SafetyPlan endpoints






    - **Property 29: Safety plan creation stores JSON**
    - **Property 30: Safety plans isolated by user**
    - **Property 31: Unauthenticated safety plan access denied**
    - **Validates: Requirements 10.1, 10.2, 10.3, 10.4**

- [x] 14. Implement SOS alert functionality





  - [x] 14.1 Create SOSLog model


    - Add fields: id (UUID), user (nullable FK), contact_preferences (JSON), location (JSON), timestamp
    - Create index on timestamp
    - Create and run migrations
    - _Requirements: 11.2_

  - [x] 14.2 Create SOSSerializer


    - Validate contact_preferences structure
    - Validate location format (lat, lng)
    - _Requirements: 11.3_

  - [x] 14.3 Write property test for SOS validation
















    - **Property 34: SOS contact data validation**
    - **Validates: Requirements 11.3**

  - [x] 14.3 Create SOSService class


    - Implement simulation mode for development
    - Log all SOS requests
    - _Requirements: 11.4_

  - [x] 14.4 Create SOS endpoint (POST /api/sos/)


    - Accept contact preferences and location
    - Create SOSLog entry
    - Call SOSService to handle alert
    - Return success response
    - _Requirements: 11.1, 11.2_

  - [x] 14.5 Write property tests for SOS endpoints







    - **Property 32: SOS requests return success**
    - **Property 33: SOS requests are logged**
    - **Validates: Requirements 11.1, 11.2**

- [x] 15. Checkpoint - Ensure all tests pass





  - Ensure all tests pass, ask the user if questions arise.


- [x] 16. Implement encryption helpers





  - [x] 16.1 Create server-side encryption utility

    - Implement encryption/decryption functions using PyNaCl
    - Load encryption key from environment variable
    - Add field-level encryption decorator
    - _Requirements: 8.4_

  - [x]* 16.2 Write property test for server-side encryption



    - **Property 25: Server-side encryption uses environment keys**
    - **Validates: Requirements 8.4**


  - [x] 16.3 Document client-side encryption helper

    - Add JavaScript encryption snippet to README
    - Document encryption algorithm (AES-GCM)
    - Document key derivation method (PBKDF2)
    - Document tradeoffs between client-side and server-side encryption
    - _Requirements: 8.1, 8.2, 8.3_

- [x] 17. Set up API documentation








  - [x] 17.1 Configure drf-spectacular

    - Add spectacular to installed apps
    - Configure schema generation settings
    - Add API title, description, version
    - _Requirements: 12.1_


  - [x] 17.2 Add schema endpoints


    - Add /swagger/ endpoint for Swagger UI
    - Add /redoc/ endpoint for ReDoc
    - Add /schema/ endpoint for OpenAPI JSON
    - _Requirements: 12.1_

  - [x] 17.3 Add docstrings to all views

    - Document request/response formats
    - Document authentication requirements
    - Document query parameters
    - Add example requests and responses
    - _Requirements: 12.3_

  - [x] 17.4 Create Postman collection

    - Add all endpoints with example requests
    - Add environment variables for base URL and tokens
    - Add example responses
    - Export to docs/postman_collection.json
    - _Requirements: 12.2, 12.3_

- [x] 18. Create seed script






  - [x] 18.1 Create scripts/seed_resources.py

    - Create demo admin account (admin@example.com / admin123)
    - Create demo regular user (user@example.com / user123)
    - Create 20+ demo resources across different categories
    - Create sample reports (some anonymous, some authenticated)
    - Add geographic diversity to resources
    - _Requirements: 1.4_


  - [x] 18.2 Add seed command to Makefile

    - Add `make seed` command
    - Document usage in README
    - _Requirements: 1.4_

- [x] 19. Set up testing infrastructure






  - [x] 19.1 Configure pytest

    - Create pytest.ini with Django settings
    - Configure test database
    - Add pytest markers (unit, property, integration)
    - _Requirements: 13.1_


  - [x] 19.2 Configure Hypothesis

    - Set minimum iterations to 100
    - Configure example database
    - Add custom strategies for models
    - _Requirements: 13.1_


  - [x] 19.3 Configure coverage

    - Set coverage target to 70%
    - Exclude migrations and tests from coverage
    - Configure HTML coverage reports
    - _Requirements: 13.2_

  - [x] 19.4 Create test fixtures


    - Create fixtures for User, Report, Resource models
    - Create authenticated client fixture
    - Create admin client fixture
    - _Requirements: 13.1_

- [x] 20. Set up CI/CD with GitHub Actions






  - [x] 20.1 Create .github/workflows/test.yml

    - Run on pull requests and pushes to main
    - Set up Python 3.11 environment
    - Install dependencies
    - Run linting (flake8, black)
    - Run tests with coverage
    - Fail if coverage < 70%
    - _Requirements: 13.3, 13.4, 13.5_


  - [x] 20.2 Configure branch protection rules

    - Require tests to pass before merge
    - Require code review
    - _Requirements: 13.5_

- [x] 21. Create comprehensive documentation





  - [x] 21.1 Create README.md


    - Add project overview
    - Add architecture diagram (Mermaid)
    - Add setup instructions (Docker and local)
    - Add environment variables list with descriptions
    - Add docker-compose up steps
    - Add test running instructions
    - Add API documentation links
    - Add deployment checklist
    - _Requirements: 12.4, 12.5_


  - [x] 21.2 Create CHANGELOG.md

    - Add initial version entry
    - Document template for future changes
    - _Requirements: 14.4_


  - [x] 21.3 Create BREAKING_CHANGES.md

    - Document breaking change policy
    - Add template for documenting breaking changes
    - _Requirements: 14.5, 15.2_

  - [x] 21.4 Create CONTRIBUTING.md


    - Document branch naming conventions
    - Document PR requirements
    - Document code style guidelines
    - _Requirements: 14.1, 14.2, 14.3_


  - [x] 21.5 Create version.txt

    - Set initial version to 1.0.0
    - _Requirements: 15.1_

- [x] 22. Final checkpoint - Ensure all tests pass





  - Ensure all tests pass, ask the user if questions arise.

- [x] 23. Prepare for frontend handoff





  - [x] 23.1 Tag initial release

    - Create git tag v1.0.0
    - Push tag to repository
    - _Requirements: 15.1_


  - [x] 23.2 Verify OpenAPI specification

    - Ensure all endpoints documented
    - Ensure example responses included
    - Verify schema is up to date
    - _Requirements: 15.5_

  - [x] 23.3 Test Postman collection


    - Verify all requests work
    - Verify example responses match actual responses
    - _Requirements: 15.4_

  - [x] 23.4 Document mock server usage


    - Add instructions for running in mock mode
    - Document mock response patterns
    - Provide mock server URL
    - _Requirements: 15.3_
