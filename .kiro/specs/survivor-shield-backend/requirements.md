# Requirements Document

## Introduction

SurvivorShield is a secure REST API backend for a survivor support application that provides anonymous reporting, resource discovery, AI-powered chat support, encrypted diary storage, and safety planning features. The system prioritizes privacy, security, and trauma-informed design while providing comprehensive developer documentation and tooling for frontend integration.

## Glossary

- **SurvivorShield**: The backend API system for the survivor support application
- **User**: An authenticated account holder who can access protected features
- **Anonymous User**: A non-authenticated visitor who can submit reports and access public resources
- **Admin**: A privileged user with access to the Django admin panel and report review capabilities
- **Report**: A submission documenting an incident, which may be anonymous or authenticated
- **Resource**: A support service or organization with contact information and location data
- **DiaryEntry**: An encrypted personal journal entry stored as ciphertext
- **SafetyPlan**: A structured document containing emergency procedures and contacts
- **ChatSession**: A conversation thread with the AI support system
- **Field-Level Encryption**: Server-side encryption of specific database fields using symmetric keys
- **Client-Side Encryption**: Encryption performed in the user's browser before transmission
- **Mock AI Mode**: A development mode that returns predefined responses without calling external AI services
- **OpenAPI**: A specification format for describing REST APIs
- **JWT**: JSON Web Token used for stateless authentication

## Requirements

### Requirement 1

**User Story:** As a developer, I want a containerized development environment, so that I can quickly set up the backend without manual dependency installation.

#### Acceptance Criteria

1. WHEN a developer runs docker-compose up THEN the SurvivorShield SHALL start the Django application and PostgreSQL database
2. WHEN the containers start THEN the SurvivorShield SHALL apply all database migrations automatically
3. WHEN the environment starts THEN the SurvivorShield SHALL load configuration from environment variables defined in .env file
4. WHEN a developer runs the seed script THEN the SurvivorShield SHALL populate the database with demo resources and test accounts
5. WHERE Docker is not available THEN the SurvivorShield SHALL provide documentation for local Python virtual environment setup

### Requirement 2

**User Story:** As a user, I want to create an account with email and password, so that I can access protected features like diary and safety plans.

#### Acceptance Criteria

1. WHEN a user submits valid email and password to /api/auth/signup/ THEN the SurvivorShield SHALL create a new User record with hashed password
2. WHEN a user submits an email that already exists THEN the SurvivorShield SHALL reject the request with a 400 status code
3. WHEN a user submits a password shorter than 8 characters THEN the SurvivorShield SHALL reject the request with validation errors
4. WHEN a user successfully signs up THEN the SurvivorShield SHALL return a JWT access token and refresh token
5. WHEN a user submits valid credentials to /api/auth/login/ THEN the SurvivorShield SHALL return JWT tokens

### Requirement 3

**User Story:** As a user, I want to authenticate using JWT tokens, so that my session remains secure and stateless.

#### Acceptance Criteria

1. WHEN a user includes a valid JWT in the Authorization header THEN the SurvivorShield SHALL authenticate the request
2. WHEN a user includes an expired JWT THEN the SurvivorShield SHALL reject the request with a 401 status code
3. WHEN a user submits a valid refresh token to /api/auth/token/refresh/ THEN the SurvivorShield SHALL return a new access token
4. WHEN a user includes a malformed JWT THEN the SurvivorShield SHALL reject the request with a 401 status code

### Requirement 4

**User Story:** As a survivor, I want to submit anonymous reports, so that I can document incidents without revealing my identity.

#### Acceptance Criteria

1. WHEN an anonymous user submits a report to POST /api/reports/ THEN the SurvivorShield SHALL create a Report record with user field set to null
2. WHEN a report is submitted THEN the SurvivorShield SHALL require title and description fields
3. WHEN a report includes location data THEN the SurvivorShield SHALL store the location as an optional field
4. WHEN a report includes file attachments THEN the SurvivorShield SHALL validate file size does not exceed 10MB per file
5. WHEN a report includes file attachments THEN the SurvivorShield SHALL validate MIME types are in the allowed list (images, PDFs, documents)
6. WHEN a report is created THEN the SurvivorShield SHALL store a timestamp and generate a unique identifier

### Requirement 5

**User Story:** As an admin, I want to review submitted reports through the Django admin panel, so that I can monitor incidents and provide support.

#### Acceptance Criteria

1. WHEN an admin accesses the Django admin panel THEN the SurvivorShield SHALL display all Report records
2. WHEN an admin views a report THEN the SurvivorShield SHALL display title, description, timestamp, tags, and reviewed_by fields
3. WHEN an admin exports reports THEN the SurvivorShield SHALL generate a CSV file with all report data
4. WHEN an admin marks a report as reviewed THEN the SurvivorShield SHALL update the reviewed_by field with the admin's identifier
5. WHEN a non-admin user attempts to access GET /api/reports/{id}/ THEN the SurvivorShield SHALL reject the request with a 403 status code

### Requirement 6

**User Story:** As a user, I want to search for support resources by location, so that I can find nearby services.

#### Acceptance Criteria

1. WHEN a user requests GET /api/resources/ with latitude and longitude parameters THEN the SurvivorShield SHALL return resources ordered by distance
2. WHEN a user requests resources without location parameters THEN the SurvivorShield SHALL return all resources without distance ordering
3. WHEN a user requests resources with a category filter THEN the SurvivorShield SHALL return only resources matching that category
4. WHEN resources are returned THEN the SurvivorShield SHALL include name, category, address, phone, website, and languages fields
5. WHEN an admin submits POST /api/resources/ with valid data THEN the SurvivorShield SHALL create a new Resource record

### Requirement 7

**User Story:** As a user, I want to store encrypted diary entries, so that my private thoughts remain confidential.

#### Acceptance Criteria

1. WHEN a user submits POST /api/diary/ with ciphertext THEN the SurvivorShield SHALL store the ciphertext without decryption
2. WHEN a user requests GET /api/diary/{id}/ THEN the SurvivorShield SHALL return the ciphertext for client-side decryption
3. WHEN an unauthenticated user attempts to access diary endpoints THEN the SurvivorShield SHALL reject the request with a 401 status code
4. WHEN a user attempts to access another user's diary entry THEN the SurvivorShield SHALL reject the request with a 403 status code
5. WHEN a diary entry is created THEN the SurvivorShield SHALL store metadata including created_at timestamp

### Requirement 8

**User Story:** As a developer, I want client-side encryption helpers, so that I can encrypt sensitive data in the browser before transmission.

#### Acceptance Criteria

1. WHEN the backend repository is cloned THEN the SurvivorShield SHALL include a JavaScript encryption helper snippet in the documentation
2. WHEN the encryption helper is used THEN the SurvivorShield SHALL document the encryption algorithm and key derivation method
3. WHEN implementing encryption THEN the SurvivorShield SHALL document the tradeoffs between client-side and server-side encryption
4. WHEN server-side field-level encryption is used THEN the SurvivorShield SHALL encrypt sensitive fields using keys stored in environment variables

### Requirement 9

**User Story:** As a user, I want to interact with an AI chatbot for support, so that I can receive guidance and resources.

#### Acceptance Criteria

1. WHEN a user submits POST /api/ai/chat/ with a message THEN the SurvivorShield SHALL return a response within 10 seconds
2. WHEN the system is in mock mode THEN the SurvivorShield SHALL return predefined trauma-informed responses without calling external APIs
3. WHEN the system is in live mode and OPENAI_API_KEY is set THEN the SurvivorShield SHALL call the OpenAI API with the user's message
4. WHEN the AI endpoint is called THEN the SurvivorShield SHALL include trauma-informed prompt templates in the system message
5. WHEN a user makes more than 10 requests per minute THEN the SurvivorShield SHALL reject additional requests with a 429 status code
6. WHEN a chat session is created THEN the SurvivorShield SHALL store messages as JSON in the ChatSession model

### Requirement 10

**User Story:** As a user, I want to create and store safety plans, so that I have emergency procedures readily available.

#### Acceptance Criteria

1. WHEN a user submits POST /api/safetyplan/ with plan content THEN the SurvivorShield SHALL create a SafetyPlan record
2. WHEN a safety plan is stored THEN the SurvivorShield SHALL save the content as JSON
3. WHEN a user requests their safety plans THEN the SurvivorShield SHALL return only plans belonging to that user
4. WHEN an unauthenticated user attempts to access safety plan endpoints THEN the SurvivorShield SHALL reject the request with a 401 status code

### Requirement 11

**User Story:** As a user, I want to trigger an SOS alert, so that I can quickly contact emergency services or trusted contacts.

#### Acceptance Criteria

1. WHEN a user submits POST /api/sos/ THEN the SurvivorShield SHALL accept the request and return a success response
2. WHEN an SOS request is received THEN the SurvivorShield SHALL log the request with timestamp and user identifier
3. WHEN an SOS request includes contact preferences THEN the SurvivorShield SHALL validate the contact data format
4. WHEN the SOS endpoint is called THEN the SurvivorShield SHALL simulate the alert action in development mode

### Requirement 12

**User Story:** As a frontend developer, I want comprehensive API documentation, so that I can integrate with the backend efficiently.

#### Acceptance Criteria

1. WHEN the backend is running THEN the SurvivorShield SHALL serve OpenAPI documentation at /swagger/
2. WHEN the repository is cloned THEN the SurvivorShield SHALL include a Postman collection with example requests for all endpoints
3. WHEN the documentation is accessed THEN the SurvivorShield SHALL include request/response examples for each endpoint
4. WHEN the README is read THEN the SurvivorShield SHALL include an architecture diagram showing component relationships
5. WHEN the README is read THEN the SurvivorShield SHALL list all required environment variables with descriptions

### Requirement 13

**User Story:** As a developer, I want automated tests with good coverage, so that I can confidently make changes without breaking functionality.

#### Acceptance Criteria

1. WHEN tests are executed THEN the SurvivorShield SHALL run all unit tests for models and endpoints using pytest
2. WHEN test coverage is measured THEN the SurvivorShield SHALL achieve at least 70% code coverage
3. WHEN a pull request is opened THEN the SurvivorShield SHALL run tests automatically via GitHub Actions
4. WHEN tests run in CI THEN the SurvivorShield SHALL execute linting checks for code quality
5. WHEN tests fail THEN the SurvivorShield SHALL prevent merging the pull request

### Requirement 14

**User Story:** As a developer, I want clear branching and PR conventions, so that the codebase remains organized and reviewable.

#### Acceptance Criteria

1. WHEN a developer creates a feature branch THEN the SurvivorShield development process SHALL require the naming pattern backend/<feature-name>
2. WHEN a developer creates a bugfix branch THEN the SurvivorShield development process SHALL require the naming pattern backend/fix/<issue>
3. WHEN a pull request is opened THEN the SurvivorShield development process SHALL require a description and link to the Postman collection
4. WHEN a pull request is merged THEN the SurvivorShield development process SHALL require an entry in CHANGELOG.md
5. WHEN breaking API changes are made THEN the SurvivorShield development process SHALL require version tagging and migration documentation

### Requirement 15

**User Story:** As a frontend developer, I want a stable API contract and mock server, so that I can develop the frontend in parallel with backend development.

#### Acceptance Criteria

1. WHEN the backend reaches a stable state THEN the SurvivorShield SHALL tag the commit with a version number
2. WHEN the API specification changes THEN the SurvivorShield SHALL document breaking changes in a dedicated section
3. WHEN frontend development begins THEN the SurvivorShield SHALL provide a mock server URL with predictable responses
4. WHEN the Postman collection is used THEN the SurvivorShield SHALL include example responses for all endpoints
5. WHEN API endpoints are modified THEN the SurvivorShield SHALL update the OpenAPI specification automatically
