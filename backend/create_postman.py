#!/usr/bin/env python3
"""Generate Postman collection for SurvivorShield API."""
import json


def create_request(name, method, path, body=None, description="", auth_required=True):
    """Helper to create a request object."""
    request = {
        "name": name,
        "request": {
            "method": method,
            "header": [{"key": "Content-Type", "value": "application/json"}],
            "url": {
                "raw": f"{{{{base_url}}}}{path}",
                "host": ["{{base_url}}"],
                "path": path.strip("/").split("/")
            },
            "description": description
        },
        "response": []
    }
    
    if auth_required:
        request["request"]["auth"] = {
            "type": "bearer",
            "bearer": [{"key": "token", "value": "{{access_token}}", "type": "string"}]
        }
    
    if body:
        request["request"]["body"] = {
            "mode": "raw",
            "raw": json.dumps(body, indent=2)
        }
    
    return request


# Base collection structure
collection = {
    "info": {
        "name": "SurvivorShield API",
        "description": "Secure REST API backend for survivor support application. "
                      "Import this collection and set base_url variable to get started.",
        "schema": "https://schema.getpostman.com/json/collection/v2.1.0/collection.json",
        "version": "1.0.0"
    },
    "variable": [
        {"key": "base_url", "value": "http://localhost:8000", "type": "string"},
        {"key": "access_token", "value": "", "type": "string"},
        {"key": "refresh_token", "value": "", "type": "string"},
    ],
    "item": []
}

# 1. Authentication
auth_folder = {
    "name": "1. Authentication",
    "description": "User registration, login, and token management",
    "item": [
        create_request(
            "Signup",
            "POST",
            "/api/auth/signup/",
            {"email": "user@example.com", "password": "password123"},
            "Register a new user account. Returns JWT tokens.",
            auth_required=False
        ),
        create_request(
            "Login",
            "POST",
            "/api/auth/login/",
            {"email": "user@example.com", "password": "password123"},
            "Authenticate with email and password. Returns JWT tokens.",
            auth_required=False
        ),
        create_request(
            "Refresh Token",
            "POST",
            "/api/auth/token/refresh/",
            {"refresh": "{{refresh_token}}"},
            "Get a new access token using refresh token.",
            auth_required=False
        ),
    ]
}

# 2. Reports
reports_folder = {
    "name": "2. Reports",
    "description": "Anonymous and authenticated incident reporting",
    "item": [
        create_request(
            "Create Report (Anonymous)",
            "POST",
            "/api/reports/",
            {
                "title": "Incident Report",
                "description": "Description of the incident",
                "location": "City, State",
                "tags": ["tag1", "tag2"]
            },
            "Submit an anonymous report. No authentication required.",
            auth_required=False
        ),
        create_request(
            "Create Report (Authenticated)",
            "POST",
            "/api/reports/",
            {
                "title": "Incident Report",
                "description": "Description of the incident",
                "location": "City, State",
                "tags": ["tag1", "tag2"]
            },
            "Submit a report as an authenticated user.",
            auth_required=True
        ),
        create_request(
            "List Reports (Admin)",
            "GET",
            "/api/reports/",
            description="List all reports. Admin only.",
            auth_required=True
        ),
        create_request(
            "Get Report (Admin)",
            "GET",
            "/api/reports/{{report_id}}/",
            description="Retrieve a specific report. Admin only.",
            auth_required=True
        ),
    ]
}

# 3. Resources
resources_folder = {
    "name": "3. Resources",
    "description": "Support resources with geolocation",
    "item": [
        create_request(
            "List All Resources",
            "GET",
            "/api/resources/",
            description="Get all resources. Public endpoint.",
            auth_required=False
        ),
        create_request(
            "List Resources by Location",
            "GET",
            "/api/resources/?lat=37.7749&lng=-122.4194&radius=50",
            description="Get resources near a location, ordered by distance.",
            auth_required=False
        ),
        create_request(
            "List Resources by Category",
            "GET",
            "/api/resources/?category=shelter",
            description="Filter resources by category.",
            auth_required=False
        ),
        create_request(
            "Get Resource",
            "GET",
            "/api/resources/{{resource_id}}/",
            description="Get a specific resource. Public endpoint.",
            auth_required=False
        ),
        create_request(
            "Create Resource (Admin)",
            "POST",
            "/api/resources/",
            {
                "name": "Support Center",
                "category": "counseling",
                "address": "123 Main St, City, State 12345",
                "lat": 37.7749,
                "lng": -122.4194,
                "phone": "+1-555-0123",
                "website": "https://example.com",
                "languages": ["English", "Spanish"]
            },
            "Create a new resource. Admin only.",
            auth_required=True
        ),
    ]
}

# 4. Diary
diary_folder = {
    "name": "4. Diary",
    "description": "Encrypted diary entries",
    "item": [
        create_request(
            "Create Diary Entry",
            "POST",
            "/api/diary/",
            {
                "ciphertext": "base64_encoded_encrypted_content_here",
                "metadata": {"mood": "calm", "tags": ["reflection"]}
            },
            "Store an encrypted diary entry. Requires authentication.",
            auth_required=True
        ),
        create_request(
            "List Diary Entries",
            "GET",
            "/api/diary/",
            description="Get all diary entries for authenticated user.",
            auth_required=True
        ),
        create_request(
            "Get Diary Entry",
            "GET",
            "/api/diary/{{diary_id}}/",
            description="Retrieve a specific diary entry.",
            auth_required=True
        ),
        create_request(
            "Delete Diary Entry",
            "DELETE",
            "/api/diary/{{diary_id}}/",
            description="Delete a diary entry.",
            auth_required=True
        ),
    ]
}

# 5. AI Chat
ai_folder = {
    "name": "5. AI Chat",
    "description": "AI-powered support chat",
    "item": [
        create_request(
            "Send Chat Message (New Session)",
            "POST",
            "/api/ai/chat/",
            {"message": "I need help coping with stress"},
            "Start a new chat session. Works for anonymous and authenticated users.",
            auth_required=False
        ),
        create_request(
            "Send Chat Message (Existing Session)",
            "POST",
            "/api/ai/chat/",
            {
                "message": "Can you tell me more about coping strategies?",
                "session_id": "{{chat_session_id}}"
            },
            "Continue an existing chat session.",
            auth_required=False
        ),
    ]
}

# 6. Safety Plan
safety_folder = {
    "name": "6. Safety Plan",
    "description": "Personal safety plans",
    "item": [
        create_request(
            "Create Safety Plan",
            "POST",
            "/api/safetyplan/",
            {
                "json_content": {
                    "emergency_contacts": [
                        {"name": "Jane Doe", "phone": "+1-555-0123", "relationship": "Friend"}
                    ],
                    "safe_places": ["Local library", "Community center"],
                    "warning_signs": ["Feeling isolated", "Increased anxiety"],
                    "coping_strategies": ["Deep breathing", "Call a friend"],
                    "reasons_to_live": ["My family", "My goals"]
                }
            },
            "Create a personalized safety plan.",
            auth_required=True
        ),
        create_request(
            "List Safety Plans",
            "GET",
            "/api/safetyplan/",
            description="Get all safety plans for authenticated user.",
            auth_required=True
        ),
        create_request(
            "Get Safety Plan",
            "GET",
            "/api/safetyplan/{{safetyplan_id}}/",
            description="Retrieve a specific safety plan.",
            auth_required=True
        ),
        create_request(
            "Update Safety Plan",
            "PUT",
            "/api/safetyplan/{{safetyplan_id}}/",
            {
                "json_content": {
                    "emergency_contacts": [
                        {"name": "Jane Doe", "phone": "+1-555-0123", "relationship": "Friend"}
                    ],
                    "safe_places": ["Local library"],
                    "warning_signs": ["Feeling isolated"],
                    "coping_strategies": ["Deep breathing"],
                    "reasons_to_live": ["My family"]
                }
            },
            "Update a safety plan.",
            auth_required=True
        ),
    ]
}

# 7. SOS
sos_folder = {
    "name": "7. SOS",
    "description": "Emergency alert system",
    "item": [
        create_request(
            "Trigger SOS Alert",
            "POST",
            "/api/sos/",
            {
                "contact_preferences": {
                    "call_emergency": True,
                    "notify_contacts": ["contact_id_1"],
                    "share_location": True
                },
                "location": {"lat": 37.7749, "lng": -122.4194}
            },
            "Trigger an emergency alert. Works for anonymous and authenticated users.",
            auth_required=False
        ),
    ]
}

# Add all folders to collection
collection["item"].extend([
    auth_folder,
    reports_folder,
    resources_folder,
    diary_folder,
    ai_folder,
    safety_folder,
    sos_folder
])

# Save to file
with open("backend/docs/postman_collection.json", "w") as f:
    json.dump(collection, f, indent=2)

print("✓ Postman collection created successfully at backend/docs/postman_collection.json")
print("✓ Import this file into Postman to test all API endpoints")
print("✓ Set the base_url variable to your API URL (default: http://localhost:8000)")
