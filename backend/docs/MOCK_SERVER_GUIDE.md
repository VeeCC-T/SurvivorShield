# Mock Server Usage Guide

**Version**: 1.0.0  
**Date**: December 4, 2025

## Overview

SurvivorShield backend provides a **mock mode** for development and testing that allows frontend developers to work with the API without requiring external services or production configurations. This guide explains how to run and use the mock server.

## What is Mock Mode?

Mock mode provides:
- ✅ **No External Dependencies**: AI chat works without OpenAI API key
- ✅ **Predictable Responses**: Consistent, trauma-informed AI responses
- ✅ **Fast Development**: No API rate limits or delays
- ✅ **Offline Development**: Work without internet connection
- ✅ **Cost-Free**: No API usage charges

## Quick Start

### 1. Configure Mock Mode

Set the following environment variable in your `.env` file:

```bash
AI_MODE=mock
```

### 2. Start the Server

Using Docker:
```bash
docker-compose up
```

Using local Python:
```bash
cd backend
python manage.py runserver
```

### 3. Verify Mock Mode

Check the server logs for:
```
AI Service initialized in MOCK mode
```

Or test the AI endpoint:
```bash
curl -X POST http://localhost:8000/api/ai/chat/ \
  -H "Content-Type: application/json" \
  -d '{"message": "Hello"}'
```

## Mock Mode Configuration

### Environment Variables

| Variable | Mock Mode Value | Description |
|----------|-----------------|-------------|
| `AI_MODE` | `mock` | Enables mock AI responses |
| `OPENAI_API_KEY` | (not required) | Not needed in mock mode |
| `DEBUG` | `True` | Recommended for development |

### Complete Mock Configuration

Example `.env` file for mock mode:

```bash
# Django Settings
SECRET_KEY=your-secret-key-min-50-chars
DEBUG=True
ALLOWED_HOSTS=localhost,127.0.0.1

# Database
DB_NAME=survivorshield
DB_USER=postgres
DB_PASSWORD=postgres
DB_HOST=db
DB_PORT=5432

# Security
ENCRYPTION_KEY=your-encryption-key
CORS_ALLOWED_ORIGINS=http://localhost:3000,http://localhost:5173

# AI Configuration - MOCK MODE
AI_MODE=mock
# OPENAI_API_KEY not required in mock mode
```

## Mock Response Patterns

### AI Chat Mock Responses

The mock AI service provides trauma-informed responses based on message content:

#### 1. Crisis/Emergency Keywords

**Triggers**: "crisis", "emergency", "suicide", "harm", "danger"

**Response Pattern**:
```
I hear that you're going through a really difficult time right now. Your safety is the most important thing. If you're in immediate danger, please:

- Call emergency services (911 in the US)
- Contact the National Suicide Prevention Lifeline: 988
- Reach out to a trusted friend or family member
- Visit your nearest emergency room

I'm here to listen and support you, but I'm not equipped to handle crisis situations. Please reach out to a professional who can provide immediate help.
```

#### 2. Support/Help Keywords

**Triggers**: "help", "support", "resources", "need"

**Response Pattern**:
```
I'm here to support you. It sounds like you're looking for help, which is a brave and important step. Here are some ways I can assist:

1. I can help you find local resources and support services
2. I can provide information about safety planning
3. I can listen without judgment as you share your thoughts
4. I can help you explore coping strategies

What would be most helpful for you right now?
```

#### 3. Feelings/Emotions Keywords

**Triggers**: "feel", "feeling", "scared", "afraid", "anxious", "sad"

**Response Pattern**:
```
Thank you for sharing how you're feeling. Your emotions are valid, and it's okay to feel this way. Many survivors experience similar feelings, and you're not alone.

It's important to remember:
- Your feelings are a normal response to difficult experiences
- Healing is not linear - there will be ups and downs
- You have the strength to get through this
- Professional support can help you process these emotions

Would you like to talk more about what you're experiencing, or would you prefer information about coping strategies?
```

#### 4. Safety/Plan Keywords

**Triggers**: "safety", "plan", "safe", "protect"

**Response Pattern**:
```
Creating a safety plan is an important step in taking care of yourself. A good safety plan includes:

1. Warning signs that you might be in danger
2. Internal coping strategies you can use
3. People and social settings that provide distraction
4. People you can ask for help
5. Professionals or agencies you can contact during a crisis
6. Ways to make your environment safer

Would you like help creating or updating your safety plan? I can guide you through the process.
```

#### 5. Default Response

**For all other messages**:
```
I'm here to listen and support you. Thank you for reaching out. As an AI assistant, I'm designed to provide trauma-informed support, but I'm not a replacement for professional help.

I can help you with:
- Finding local resources and support services
- Creating safety plans
- Exploring coping strategies
- Providing a non-judgmental space to share

What would you like to talk about today?
```

### Other Mock Behaviors

#### Authentication
- ✅ **Signup/Login**: Works normally with database
- ✅ **JWT Tokens**: Generated and validated normally
- ✅ **Password Hashing**: Full security maintained

#### Reports
- ✅ **Anonymous Reports**: Fully functional
- ✅ **File Uploads**: Stored locally (no cloud storage needed)
- ✅ **Admin Review**: Full functionality

#### Resources
- ✅ **Geo-filtering**: Haversine distance calculation works
- ✅ **Category Filtering**: Full functionality
- ✅ **CRUD Operations**: All operations work

#### Diary
- ✅ **Encryption**: Client-side encryption recommended
- ✅ **Storage**: Ciphertext stored in database
- ✅ **User Isolation**: Full privacy maintained

#### Safety Plans
- ✅ **JSON Storage**: Full functionality
- ✅ **User Isolation**: Full privacy maintained

#### SOS Alerts
- ✅ **Simulation Mode**: Logs alerts without external calls
- ✅ **Response**: Returns success with simulated actions

## Mock Server URL

When running locally:
```
http://localhost:8000
```

When running with Docker:
```
http://localhost:8000
```

## API Endpoints in Mock Mode

All endpoints work identically in mock mode:

### Authentication
- `POST /api/auth/signup/` - ✅ Fully functional
- `POST /api/auth/login/` - ✅ Fully functional
- `POST /api/auth/token/refresh/` - ✅ Fully functional

### Reports
- `POST /api/reports/` - ✅ Fully functional
- `GET /api/reports/` - ✅ Fully functional (admin)
- `GET /api/reports/{id}/` - ✅ Fully functional (admin)

### Resources
- `GET /api/resources/` - ✅ Fully functional
- `POST /api/resources/` - ✅ Fully functional (admin)
- `GET /api/resources/{id}/` - ✅ Fully functional

### Diary
- `POST /api/diary/` - ✅ Fully functional
- `GET /api/diary/` - ✅ Fully functional
- `GET /api/diary/{id}/` - ✅ Fully functional

### AI Chat
- `POST /api/ai/chat/` - ✅ **Mock responses** (no OpenAI API)

### Safety Plan
- `POST /api/safetyplan/` - ✅ Fully functional
- `GET /api/safetyplan/` - ✅ Fully functional
- `GET /api/safetyplan/{id}/` - ✅ Fully functional

### SOS
- `POST /api/sos/` - ✅ **Simulation mode** (no real alerts)

### Health Check
- `GET /health/` - ✅ Fully functional

## Testing with Mock Server

### Using Postman

1. Import the collection: `backend/docs/postman_collection.json`
2. Set `base_url` to `http://localhost:8000`
3. Run requests normally - mock mode is transparent

### Using cURL

```bash
# Test AI chat in mock mode
curl -X POST http://localhost:8000/api/ai/chat/ \
  -H "Content-Type: application/json" \
  -d '{
    "message": "I need help with safety planning"
  }'

# Expected response (mock)
{
  "session_id": "123e4567-e89b-12d3-a456-426614174000",
  "message": "I need help with safety planning",
  "response": "Creating a safety plan is an important step...",
  "timestamp": "2025-12-04T10:30:00Z"
}
```

### Using JavaScript/Frontend

```javascript
// AI Chat in mock mode
const response = await fetch('http://localhost:8000/api/ai/chat/', {
  method: 'POST',
  headers: {
    'Content-Type': 'application/json',
  },
  body: JSON.stringify({
    message: 'Hello, I need support'
  })
});

const data = await response.json();
console.log(data.response); // Mock trauma-informed response
```

## Switching Between Mock and Live Mode

### To Enable Mock Mode

1. Update `.env`:
   ```bash
   AI_MODE=mock
   ```

2. Restart server:
   ```bash
   docker-compose restart
   ```

### To Enable Live Mode

1. Update `.env`:
   ```bash
   AI_MODE=live
   OPENAI_API_KEY=sk-your-api-key-here
   ```

2. Restart server:
   ```bash
   docker-compose restart
   ```

3. Verify in logs:
   ```
   AI Service initialized in LIVE mode with OpenAI
   ```

## Mock Mode Advantages

### For Frontend Development
- ✅ **No API Keys Required**: Start developing immediately
- ✅ **Predictable Responses**: Easier to test UI states
- ✅ **No Rate Limits**: Test as much as needed
- ✅ **Offline Work**: No internet required
- ✅ **Fast Responses**: No network latency

### For Testing
- ✅ **Consistent Behavior**: Same responses every time
- ✅ **No External Dependencies**: Tests don't fail due to API issues
- ✅ **Cost-Free**: No API usage charges
- ✅ **CI/CD Friendly**: Works in automated pipelines

### For Demos
- ✅ **Reliable**: No API failures during presentations
- ✅ **Controlled**: Know exactly what responses will be
- ✅ **Professional**: Trauma-informed responses always appropriate

## Mock Mode Limitations

### What Mock Mode Does NOT Do

- ❌ **Real AI Conversations**: Responses are pattern-based, not contextual
- ❌ **Learning**: Mock AI doesn't learn from conversations
- ❌ **Complex Queries**: Limited to predefined response patterns
- ❌ **External Integrations**: No real emergency service notifications

### When to Use Live Mode

Use live mode when you need:
- Real AI conversation capabilities
- Context-aware responses
- Production-ready behavior
- Integration testing with external services

## Troubleshooting

### Mock Mode Not Working

**Problem**: AI responses seem to call external API

**Solution**:
1. Check `.env` file: `AI_MODE=mock`
2. Restart server: `docker-compose restart`
3. Check logs for "MOCK mode" confirmation

### Responses Not Matching Patterns

**Problem**: Mock responses don't match expected patterns

**Solution**:
1. Check message content for keywords
2. Review `backend/aichat/services.py` for response logic
3. Ensure server is running in mock mode

### Server Not Starting

**Problem**: Server fails to start in mock mode

**Solution**:
1. Check all required environment variables are set
2. Verify database is running: `docker-compose ps`
3. Check logs: `docker-compose logs web`

## Demo Credentials

For testing with mock server:

### Regular User
- **Email**: `user@example.com`
- **Password**: `user123`

### Admin User
- **Email**: `admin@example.com`
- **Password**: `admin123`

Create these accounts using the seed script:
```bash
docker-compose exec web python manage.py seed_data
```

## Mock Server Performance

### Response Times

| Endpoint | Mock Mode | Live Mode |
|----------|-----------|-----------|
| Authentication | ~50ms | ~50ms |
| Reports | ~30ms | ~30ms |
| Resources | ~40ms | ~40ms |
| Diary | ~30ms | ~30ms |
| AI Chat | ~10ms | ~2000ms |
| Safety Plan | ~30ms | ~30ms |
| SOS | ~20ms | ~20ms |

Mock mode AI responses are **200x faster** than live mode!

## Best Practices

### Development Workflow

1. **Start with Mock Mode**: Develop UI and logic
2. **Test with Mock**: Verify all features work
3. **Switch to Live**: Test real AI integration
4. **Deploy with Live**: Use live mode in production

### Testing Strategy

1. **Unit Tests**: Always use mock mode
2. **Integration Tests**: Use mock mode for speed
3. **E2E Tests**: Use live mode for production validation

### Frontend Integration

1. **Environment Variables**: Make AI mode configurable
2. **Error Handling**: Handle both mock and live responses
3. **Loading States**: Mock is fast, but show loading UI
4. **Fallback**: Gracefully handle mode switches

## Additional Resources

- **OpenAPI Specification**: `backend/docs/openapi-schema.yml`
- **Postman Collection**: `backend/docs/postman_collection.json`
- **API Documentation**: http://localhost:8000/swagger/
- **Source Code**: `backend/aichat/services.py`

## Support

For issues with mock mode:
1. Check environment variables
2. Verify server logs
3. Review this guide
4. Check GitHub issues

## Conclusion

Mock mode provides a complete, fast, and reliable development environment for frontend integration. All endpoints work identically to live mode, with the AI chat providing predictable, trauma-informed responses without external dependencies.

**Mock Server URL**: `http://localhost:8000`  
**Status**: ✅ Ready for frontend development  
**Version**: 1.0.0
