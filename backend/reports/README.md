# Reports Module

This module implements the Report model and API endpoints for the SurvivorShield backend.

## Overview

The Reports module allows both anonymous and authenticated users to submit incident reports with optional file attachments. Only admin users can view submitted reports.

## Features

- **Anonymous Reporting**: Users can submit reports without authentication
- **Authenticated Reporting**: Logged-in users can submit reports linked to their account
- **File Attachments**: Support for uploading images, PDFs, and documents (max 10MB per file)
- **Admin Access**: Only admin users can view and manage reports
- **Secure Storage**: Files stored with UUID-based names to prevent path traversal attacks

## API Endpoints

### Create Report
- **Endpoint**: `POST /api/reports/`
- **Authentication**: Optional (anonymous or authenticated)
- **Request Body**:
  ```json
  {
    "title": "Report Title",
    "description": "Detailed description",
    "location": "Optional location",
    "tags": ["tag1", "tag2"],
    "files": [<file1>, <file2>]
  }
  ```
- **Response**: `201 Created`
  ```json
  {
    "id": "uuid",
    "user": "user@example.com" or null,
    "title": "Report Title",
    "description": "Detailed description",
    "attachments": ["path/to/file1", "path/to/file2"],
    "location": "Optional location",
    "timestamp": "2025-01-01T00:00:00Z",
    "tags": ["tag1", "tag2"],
    "reviewed_by": null,
    "created_at": "2025-01-01T00:00:00Z"
  }
  ```

### List Reports (Admin Only)
- **Endpoint**: `GET /api/reports/`
- **Authentication**: Required (admin only)
- **Response**: `200 OK`
  ```json
  {
    "count": 10,
    "next": null,
    "previous": null,
    "results": [...]
  }
  ```

### Retrieve Report (Admin Only)
- **Endpoint**: `GET /api/reports/{id}/`
- **Authentication**: Required (admin only)
- **Response**: `200 OK` (same format as create response)

## File Upload Validation

### Size Limits
- Maximum file size: **10MB per file**
- Validation error returned if exceeded

### Allowed MIME Types
- **Images**: `image/jpeg`, `image/png`, `image/gif`, `image/bmp`, `image/webp`, `image/svg+xml`
- **PDFs**: `application/pdf`
- **Microsoft Word**: `application/msword`, `application/vnd.openxmlformats-officedocument.wordprocessingml.document`
- **Microsoft Excel**: `application/vnd.ms-excel`, `application/vnd.openxmlformats-officedocument.spreadsheetml.sheet`
- **Microsoft PowerPoint**: `application/vnd.ms-powerpoint`, `application/vnd.openxmlformats-officedocument.presentationml.presentation`
- **Text files**: `text/plain`

## Database Model

### Report Model Fields
- `id` (UUID): Primary key
- `user` (FK to User, nullable): User who submitted the report (null for anonymous)
- `title` (CharField): Report title (required)
- `description` (TextField): Detailed description (required)
- `attachments` (JSONField): List of file paths
- `location` (CharField, nullable): Optional location information
- `timestamp` (DateTimeField): When the report was created (auto)
- `tags` (JSONField): List of tags for categorization
- `reviewed_by` (FK to User, nullable): Admin who reviewed the report
- `created_at` (DateTimeField): Record creation timestamp (auto)

### Indexes
- `timestamp` (descending): For chronological queries
- `reviewed_by`: For filtering by review status

## Permissions

### IsAdminOrCreateOnly
Custom permission class that:
- Allows **anyone** (anonymous or authenticated) to create reports (POST)
- Allows **only admin users** to list or retrieve reports (GET)
- Denies all other operations (PUT, PATCH, DELETE)

## File Storage

Files are stored securely with:
- **UUID-based filenames**: Prevents path traversal attacks
- **Organized by date**: `reports/YYYY/MM/uuid.ext`
- **Separate from web root**: Files not directly accessible via URL

## Testing

### Unit Tests
- Model creation (anonymous and authenticated)
- Field validation (title, description required)
- Optional fields (location, tags)
- Endpoint permissions (anonymous create, admin view)

### File Validation Tests
- File size validation (within and exceeding limits)
- MIME type validation (allowed and disallowed types)
- Combined validation checks

Run tests with:
```bash
pytest tests/test_report_basic.py -v
pytest tests/test_file_validation.py -v
```

## Django Admin

Reports can be managed through the Django admin panel at `/admin/`:
- List view with title, timestamp, user, reviewed_by, location
- Filtering by timestamp and reviewed_by
- Search by title, description, location
- Read-only fields for sensitive data (id, timestamp, attachments)

## Requirements Validated

This implementation validates the following requirements:
- **4.1**: Anonymous report submission with null user field
- **4.2**: Required title and description fields
- **4.3**: Optional location field
- **4.4**: File size validation (max 10MB)
- **4.5**: MIME type validation
- **4.6**: Automatic timestamp and ID generation
- **5.5**: Admin-only access to report viewing

## Next Steps

The following optional tasks are marked for future implementation:
- Property-based tests for file validation (6.3)
- Property-based tests for Report creation (6.6)
- Property-based tests for admin authorization (6.7)
