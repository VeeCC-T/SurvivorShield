# Breaking Changes

This document tracks all breaking changes to the SurvivorShield API and provides migration guides for each version.

## What Constitutes a Breaking Change?

A breaking change is any modification that requires frontend or API consumers to update their code. This includes:

- ❌ Removing or renaming API endpoints
- ❌ Removing or renaming request/response fields
- ❌ Changing field types or validation rules
- ❌ Changing authentication or authorization requirements
- ❌ Modifying error response formats
- ❌ Changing default behaviors that affect existing functionality
- ❌ Removing or changing query parameters
- ❌ Modifying HTTP status codes for existing endpoints

## Breaking Change Policy

### Version Numbering

We follow [Semantic Versioning](https://semver.org/):

- **MAJOR version** (X.0.0): Contains breaking changes
- **MINOR version** (0.X.0): Adds functionality in a backwards-compatible manner
- **PATCH version** (0.0.X): Backwards-compatible bug fixes

### Deprecation Process

Before introducing a breaking change, we follow this process:

1. **Deprecation Notice** (Version N):
   - Mark the feature as deprecated in the API documentation
   - Add deprecation warnings in API responses (via headers or response body)
   - Document the deprecation in CHANGELOG.md
   - Provide migration guide in this document

2. **Deprecation Period** (Version N+1):
   - Feature remains functional but deprecated
   - Warnings continue to be displayed
   - Minimum deprecation period: 1 minor version or 3 months (whichever is longer)

3. **Removal** (Version N+2):
   - Feature is removed in the next major version
   - Breaking change documented in this file
   - Migration guide provided

### Communication

Breaking changes are communicated through:

- ✅ This BREAKING_CHANGES.md document
- ✅ CHANGELOG.md entries
- ✅ API documentation updates
- ✅ Release notes
- ✅ Email notifications to registered API consumers (if applicable)
- ✅ Deprecation warnings in API responses

## Version History

### Version 1.0.0 (2024-12-04)

**Initial Release** - No breaking changes (baseline version)

This is the first stable release of the SurvivorShield API. All endpoints and features documented in version 1.0.0 are considered the baseline for future compatibility.

---

## Breaking Changes Template

When documenting a breaking change, use this template:

```markdown
### Version X.Y.Z (YYYY-MM-DD)

#### Breaking Change: [Brief Description]

**Affected Endpoints:**
- `METHOD /api/endpoint/`

**What Changed:**
[Detailed description of what changed]

**Reason:**
[Why this change was necessary]

**Migration Guide:**

**Before (Version X.Y.Z):**
```json
{
  "old_field": "value"
}
```

**After (Version X.Y.Z):**
```json
{
  "new_field": "value"
}
```

**Steps to Migrate:**
1. Update your code to use `new_field` instead of `old_field`
2. Test your integration with the new API version
3. Deploy your changes

**Deprecation Timeline:**
- Deprecated in: Version X.Y.Z (YYYY-MM-DD)
- Removed in: Version X.Y.Z (YYYY-MM-DD)

---
```

## Example Breaking Changes

Below are examples of how breaking changes should be documented:

### Example 1: Field Rename

```markdown
### Version 2.0.0 (2025-01-15)

#### Breaking Change: Report `timestamp` field renamed to `created_at`

**Affected Endpoints:**
- `GET /api/reports/`
- `GET /api/reports/{id}/`
- `POST /api/reports/`

**What Changed:**
The `timestamp` field in the Report model has been renamed to `created_at` for consistency with other models in the API.

**Reason:**
To maintain consistency across all API models, which use `created_at` and `updated_at` for timestamp fields.

**Migration Guide:**

**Before (Version 1.x):**
```json
{
  "id": "123e4567-e89b-12d3-a456-426614174000",
  "title": "Incident Report",
  "timestamp": "2024-12-04T10:30:00Z"
}
```

**After (Version 2.0.0):**
```json
{
  "id": "123e4567-e89b-12d3-a456-426614174000",
  "title": "Incident Report",
  "created_at": "2024-12-04T10:30:00Z"
}
```

**Steps to Migrate:**
1. Update all references from `report.timestamp` to `report.created_at` in your frontend code
2. Update any filtering or sorting logic that uses the `timestamp` field
3. Test your integration thoroughly
4. Deploy your changes before upgrading to version 2.0.0

**Deprecation Timeline:**
- Deprecated in: Version 1.5.0 (2024-12-15)
- Removed in: Version 2.0.0 (2025-01-15)
```

### Example 2: Authentication Change

```markdown
### Version 3.0.0 (2025-06-01)

#### Breaking Change: JWT token format updated

**Affected Endpoints:**
- All authenticated endpoints

**What Changed:**
JWT tokens now use RS256 (RSA) algorithm instead of HS256 (HMAC) for improved security.

**Reason:**
RS256 provides better security for distributed systems and allows for public key verification.

**Migration Guide:**

**Before (Version 2.x):**
- Tokens signed with HS256 using shared secret
- Token verification requires SECRET_KEY

**After (Version 3.0.0):**
- Tokens signed with RS256 using private key
- Token verification uses public key
- Public key available at `/api/auth/public-key/`

**Steps to Migrate:**
1. Update your JWT verification library to support RS256
2. Fetch the public key from `/api/auth/public-key/`
3. Update token verification to use the public key
4. Test token validation thoroughly
5. All existing tokens will be invalidated - users must re-authenticate

**Deprecation Timeline:**
- Announced in: Version 2.5.0 (2025-05-01)
- Implemented in: Version 3.0.0 (2025-06-01)
- No deprecation period (security-related change)
```

### Example 3: Endpoint Removal

```markdown
### Version 2.0.0 (2025-01-15)

#### Breaking Change: Removed `/api/auth/passwordless/` endpoint

**Affected Endpoints:**
- `POST /api/auth/passwordless/` (REMOVED)

**What Changed:**
The passwordless authentication endpoint has been removed due to low usage and security concerns.

**Reason:**
The feature was rarely used and added unnecessary complexity to the authentication system.

**Migration Guide:**

**Before (Version 1.x):**
```javascript
// Passwordless authentication
const response = await fetch('/api/auth/passwordless/', {
  method: 'POST',
  body: JSON.stringify({ email: 'user@example.com' })
});
```

**After (Version 2.0.0):**
```javascript
// Use standard email/password authentication
const response = await fetch('/api/auth/login/', {
  method: 'POST',
  body: JSON.stringify({
    email: 'user@example.com',
    password: 'user-password'
  })
});
```

**Steps to Migrate:**
1. Remove all code that uses the `/api/auth/passwordless/` endpoint
2. Implement standard email/password authentication
3. Update user flows to require password entry
4. Communicate the change to your users

**Deprecation Timeline:**
- Deprecated in: Version 1.3.0 (2024-11-01)
- Removed in: Version 2.0.0 (2025-01-15)
```

## Staying Updated

To stay informed about breaking changes:

1. **Subscribe to Releases**: Watch the GitHub repository for new releases
2. **Review CHANGELOG.md**: Check the changelog before upgrading
3. **Read Release Notes**: Review detailed release notes for each version
4. **Test in Staging**: Always test upgrades in a staging environment first
5. **Monitor Deprecation Warnings**: Pay attention to deprecation warnings in API responses

## Questions or Concerns?

If you have questions about a breaking change or need help migrating:

- 📖 Check the migration guide in this document
- 💬 Open a discussion on GitHub
- 🐛 Report issues if you encounter problems during migration
- 📧 Contact the maintainers for enterprise support

## Related Documentation

- [CHANGELOG.md](CHANGELOG.md) - Complete version history
- [CONTRIBUTING.md](CONTRIBUTING.md) - How to contribute
- [README.md](README.md) - Project overview and setup
- [API Documentation](http://localhost:8000/swagger/) - Interactive API docs
