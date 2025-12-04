# SafetyPlan Module

## Overview

The SafetyPlan module provides secure storage and management of personalized safety plans for authenticated users. Safety plans contain emergency procedures, contacts, and coping strategies that users can access when needed.

## Features

- **User-Specific Plans**: Each user can create and manage their own safety plans
- **JSON Storage**: Plans are stored as structured JSON with validated schema
- **Full CRUD Operations**: Create, read, update, and delete safety plans
- **Privacy Protection**: Users can only access their own plans
- **Structured Validation**: Ensures all required fields are present and properly formatted

## API Endpoints

### POST /api/safetyplan/
Create a new safety plan (authenticated users only).

**Request Body:**
```json
{
  "json_content": {
    "emergency_contacts": [
      {
        "name": "John Doe",
        "phone": "555-1234",
        "relationship": "Friend"
      }
    ],
    "safe_places": ["Library", "Community Center"],
    "warning_signs": ["Feeling overwhelmed", "Isolation"],
    "coping_strategies": ["Deep breathing", "Call a friend"],
    "reasons_to_live": ["Family", "Future goals"]
  }
}
```

**Response:** 201 Created
```json
{
  "id": "uuid",
  "json_content": { ... },
  "created_at": "2024-01-01T00:00:00Z",
  "updated_at": "2024-01-01T00:00:00Z"
}
```

### GET /api/safetyplan/
List all safety plans for the authenticated user.

**Response:** 200 OK
```json
{
  "count": 1,
  "next": null,
  "previous": null,
  "results": [
    {
      "id": "uuid",
      "json_content": { ... },
      "created_at": "2024-01-01T00:00:00Z",
      "updated_at": "2024-01-01T00:00:00Z"
    }
  ]
}
```

### GET /api/safetyplan/{id}/
Retrieve a specific safety plan (user's own plan only).

**Response:** 200 OK
```json
{
  "id": "uuid",
  "json_content": { ... },
  "created_at": "2024-01-01T00:00:00Z",
  "updated_at": "2024-01-01T00:00:00Z"
}
```

### PUT/PATCH /api/safetyplan/{id}/
Update a safety plan (user's own plan only).

**Request Body:** Same as POST

**Response:** 200 OK

### DELETE /api/safetyplan/{id}/
Delete a safety plan (user's own plan only).

**Response:** 204 No Content

## Data Model

### SafetyPlan

| Field | Type | Description |
|-------|------|-------------|
| id | UUID | Primary key |
| user | ForeignKey | Reference to User model |
| json_content | JSON | Safety plan content |
| created_at | DateTime | Creation timestamp |
| updated_at | DateTime | Last update timestamp |

### JSON Content Schema

The `json_content` field must contain the following structure:

```json
{
  "emergency_contacts": [
    {
      "name": "string (required)",
      "phone": "string (required)",
      "relationship": "string (required)"
    }
  ],
  "safe_places": ["string"],
  "warning_signs": ["string"],
  "coping_strategies": ["string"],
  "reasons_to_live": ["string"]
}
```

All top-level fields are required. Arrays can be empty but must be present.

## Validation

The serializer validates:

1. **Required Fields**: All five top-level fields must be present
2. **Data Types**: 
   - `emergency_contacts` must be a list of objects
   - Other fields must be lists of strings
3. **Emergency Contact Structure**: Each contact must have `name`, `phone`, and `relationship` fields

## Security

- **Authentication Required**: All endpoints require JWT authentication
- **User Isolation**: Users can only access their own safety plans
- **Permission Enforcement**: The `IsOwner` permission class ensures users cannot access other users' plans

## Testing

The module includes comprehensive tests covering:

- Model creation and validation
- CRUD operations
- Authentication requirements
- User isolation
- JSON structure validation
- Emergency contact validation

Run tests with:
```bash
pytest tests/test_safetyplan_basic.py -v
```

## Implementation Details

### Files

- `models.py`: SafetyPlan model definition
- `serializers.py`: SafetyPlanSerializer with JSON validation
- `views.py`: SafetyPlanViewSet with CRUD operations
- `permissions.py`: IsOwner permission class
- `urls.py`: URL routing configuration
- `admin.py`: Django admin interface

### Database Indexes

- Index on `user` field for efficient querying of user's plans

### Related Requirements

This module implements:
- Requirement 10.1: Safety plan creation and storage
- Requirement 10.2: JSON content validation
- Requirement 10.3: User-specific plan isolation
- Requirement 10.4: Authentication enforcement

## Usage Example

```python
from rest_framework.test import APIClient
from rest_framework_simplejwt.tokens import RefreshToken

# Authenticate
client = APIClient()
refresh = RefreshToken.for_user(user)
client.credentials(HTTP_AUTHORIZATION=f'Bearer {refresh.access_token}')

# Create a safety plan
response = client.post('/api/safetyplan/', {
    'json_content': {
        'emergency_contacts': [
            {'name': 'Jane', 'phone': '555-5678', 'relationship': 'Sister'}
        ],
        'safe_places': ['Home', 'Park'],
        'warning_signs': ['Anxiety'],
        'coping_strategies': ['Meditation'],
        'reasons_to_live': ['Family']
    }
}, format='json')

# List plans
response = client.get('/api/safetyplan/')

# Update a plan
response = client.put(f'/api/safetyplan/{plan_id}/', {
    'json_content': { ... }
}, format='json')

# Delete a plan
response = client.delete(f'/api/safetyplan/{plan_id}/')
```
