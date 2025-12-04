# SurvivorShield API Documentation

This directory contains API documentation and testing resources.

## Files

- `postman_collection.json` - Postman collection with all API endpoints
- `../schema.yml` - OpenAPI 3.0 specification (auto-generated)

## Using the Postman Collection

1. Import `postman_collection.json` into Postman
2. Set the environment variables:
   - `base_url`: API base URL (default: http://localhost:8000)
   - `access_token`: JWT access token (obtained from signup/login)
   - `refresh_token`: JWT refresh token
3. Run the "Signup" or "Login" request first to get tokens
4. Tokens are automatically saved to environment variables
5. Other requests will use the access token automatically

## API Documentation URLs

When the server is running:

- Swagger UI: http://localhost:8000/swagger/
- ReDoc: http://localhost:8000/redoc/
- OpenAPI Schema: http://localhost:8000/api/schema/

## Quick Start

1. Start the server: `docker-compose up`
2. Create an account: POST /api/auth/signup/
3. Get your JWT tokens
4. Use the tokens in the Authorization header: `Bearer <access_token>`
