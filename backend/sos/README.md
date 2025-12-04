# SOS Alert Module

## Overview

The SOS module provides emergency alert functionality for the SurvivorShield application. It allows users (both authenticated and anonymous) to trigger emergency alerts with customizable contact preferences and location sharing.

## Features

- **Anonymous and Authenticated Alerts**: SOS alerts can be triggered by both logged-in users and anonymous visitors
- **Contact Preferences**: Configurable options for emergency services, contact notifications, and location sharing
- **Location Tracking**: Optional GPS coordinates for emergency response
- **Audit Logging**: All SOS requests are logged with timestamps for audit purposes
- **Simulation Mode**: Development-friendly simulation mode that logs alerts without contacting actual emergency services

## Models

### SOSLog

Stores all SOS alert requests with the following fields:

- `id` (UUID): Unique identifier for the alert
- `user` (FK to User, nullable): Associated user if authenticated
- `contact_preferences` (JSON): Emergency contact preferences
- `location` (JSON): GPS coordinates (lat, lng)
- `timestamp` (DateTime): When the alert was triggered

## API Endpoints

### POST /api/sos/

Trigger an SOS alert.

**Authentication**: Not required (accessible to anonymous users)

**Request Body**:
```json
{
  "contact_preferences": {
    "call_emergency": true,
    "notify_contacts": ["contact_id_1", "contact_id_2"],
    "share_location": true
  },
  "location": {
    "lat": 37.7749,
    "lng": -122.4194
  }
}
```

**Response** (201 Created):
```json
{
  "status": "success",
  "message": "SOS alert processed (simulation mode)",
  "alert_id": "123e4567-e89b-12d3-a456-426614174000",
  "actions_taken": [
    "Emergency services would be contacted",
    "Would notify 2 emergency contact(s)",
    "Location would be shared"
  ]
}
```

**Validation Rules**:

- `contact_preferences` must include:
  - `call_emergency` (boolean)
  - `notify_contacts` (array)
  - `share_location` (boolean)

- `location` must include:
  - `lat` (number, -90 to 90)
  - `lng` (number, -180 to 180)

## Services

### SOSService

Handles the processing of SOS alerts.

**Current Implementation**: Simulation mode
- Logs all alert details
- Returns success response with simulated actions
- Does not contact actual emergency services

**Future Production Implementation**:
- Integration with emergency services APIs
- SMS/email notifications to emergency contacts
- Real-time location sharing
- Integration with local emergency response systems

## Admin Interface

The Django admin provides a read-only view of all SOS logs:

- **List View**: Shows alert ID, user, timestamp, and location summary
- **Filters**: Filter by timestamp
- **Search**: Search by user email or alert ID
- **Permissions**: 
  - Cannot add SOS logs through admin (must come from API)
  - Cannot delete SOS logs (for audit trail)

## Security Considerations

1. **Anonymous Access**: The endpoint is intentionally accessible without authentication for emergency situations
2. **Rate Limiting**: Consider implementing rate limiting in production to prevent abuse
3. **Data Privacy**: Location data is sensitive and should be handled according to privacy regulations
4. **Audit Trail**: All SOS requests are logged and cannot be deleted through the admin interface

## Testing

Basic tests are provided in `backend/tests/test_sos_basic.py`:

- Endpoint accessibility
- Valid data submission
- Authenticated vs anonymous users
- Validation of contact preferences
- Validation of location format
- Latitude/longitude range validation

Run tests:
```bash
pytest tests/test_sos_basic.py -v
```

## Development vs Production

### Development Mode (Current)
- All alerts are simulated
- Logs show what actions would be taken
- No external API calls
- Safe for testing

### Production Mode (Future)
- Actual emergency service integration
- Real contact notifications
- Location sharing with emergency responders
- Requires additional configuration and API keys

## Requirements Validated

This module validates the following requirements:

- **11.1**: SOS endpoint accepts requests and returns success
- **11.2**: SOS requests are logged with timestamp and user identifier
- **11.3**: Contact preferences are validated
- **11.4**: Simulation mode for development

## Future Enhancements

1. **Emergency Service Integration**: Connect with local emergency services APIs
2. **Contact Management**: Allow users to pre-configure emergency contacts
3. **Location History**: Track location history for safety monitoring
4. **Escalation Rules**: Automatic escalation if no response received
5. **Multi-channel Notifications**: SMS, email, push notifications
6. **Geofencing**: Trigger alerts based on location boundaries
7. **Silent Alerts**: Discrete alert mechanisms for dangerous situations
