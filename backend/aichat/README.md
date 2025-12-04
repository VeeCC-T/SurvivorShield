# AI Chat Module

## Overview

The AI Chat module provides trauma-informed AI assistant functionality for SurvivorShield. It supports both mock and live modes, with rate limiting and session management.

## Features

- **Mock Mode**: Predefined trauma-informed responses for development
- **Live Mode**: OpenAI API integration for dynamic responses
- **Rate Limiting**: 10 requests per minute per user
- **Session Management**: Conversation history stored in database
- **Anonymous & Authenticated**: Works for both user types
- **Trauma-Informed**: All responses follow trauma-informed guidelines

## Models

### ChatSession

Stores conversation sessions with messages as JSON.

**Fields:**
- `id` (UUID): Primary key
- `user` (FK): Optional user reference (null for anonymous)
- `messages` (JSON): Array of message objects
- `created_at` (DateTime): Session creation timestamp
- `updated_at` (DateTime): Last update timestamp

**Message Format:**
```json
{
  "role": "user|assistant",
  "content": "message text",
  "timestamp": "ISO 8601 timestamp"
}
```

## API Endpoints

### POST /api/ai/chat/

Send a message to the AI assistant.

**Request:**
```json
{
  "message": "I need help",
  "session_id": "optional-uuid"
}
```

**Response:**
```json
{
  "session_id": "uuid",
  "message": "I need help",
  "response": "AI assistant response",
  "timestamp": "2024-01-01T00:00:00"
}
```

**Rate Limit:** 10 requests per minute per user

**Status Codes:**
- 200: Success
- 400: Invalid request
- 403: Forbidden (wrong session owner)
- 404: Session not found
- 429: Rate limit exceeded

## Configuration

### Environment Variables

- `AI_MODE`: Set to `mock` or `live` (default: `mock`)
- `OPENAI_API_KEY`: Required for live mode

### Mock Mode

Mock mode returns predefined responses based on keywords:

- **"help"**: Resource suggestions and hotline numbers
- **"emergency"**: Crisis hotline information
- **"safe"/"safety"**: Safety planning guidance
- **Default**: Empathetic acknowledgment

### Live Mode

Live mode requires:
1. `AI_MODE=live` in environment
2. `OPENAI_API_KEY` set with valid OpenAI API key
3. OpenAI Python library installed: `pip install openai`

**Features:**
- Uses GPT-3.5-turbo model
- 10-second timeout on API calls
- Trauma-informed system prompt
- Conversation history for context

## Services

### AIService

Main service class for AI interactions.

**Methods:**
- `get_response(message, conversation_history)`: Get AI response
- `_get_mock_response(message)`: Get mock response
- `_get_live_response(message, conversation_history)`: Get OpenAI response

## Rate Limiting

### AIChatRateThrottle

Custom throttle class that limits requests to 10 per minute per user.

**Implementation:**
- Uses Django cache framework
- Tracks by user ID (authenticated) or IP (anonymous)
- Returns 429 status when limit exceeded
- Resets after 60 seconds

**Cache Configuration:**
- Default: LocMemCache (in-memory)
- Production: Redis recommended

## Testing

### Test Files

- `tests/test_aichat_basic.py`: Basic functionality tests
- `tests/test_aichat_rate_limiting.py`: Rate limiting tests

### Running Tests

```bash
# Run all AI chat tests
pytest tests/test_aichat_basic.py tests/test_aichat_rate_limiting.py -v

# Run with coverage
pytest tests/test_aichat_basic.py tests/test_aichat_rate_limiting.py --cov=aichat
```

## Admin Interface

ChatSession model is registered in Django admin with:
- List display: ID, user, message count, timestamps
- Filters: Created date, updated date
- Search: Session ID, user email
- Read-only: ID, timestamps
- Manual creation disabled

## Security Considerations

1. **Rate Limiting**: Prevents abuse of AI endpoint
2. **Session Ownership**: Users can only access their own sessions
3. **Anonymous Support**: No authentication required for basic use
4. **Timeout Protection**: 10-second timeout prevents hanging requests
5. **Error Handling**: Generic error messages don't leak sensitive info

## Trauma-Informed Design

All AI responses follow trauma-informed principles:
- Empathetic and non-judgmental
- Focused on safety and empowerment
- Respectful of user autonomy
- Informative about resources
- Never providing medical/legal advice
- Encouraging professional help when appropriate

## Future Enhancements

- [ ] Add conversation export functionality
- [ ] Implement conversation search
- [ ] Add sentiment analysis
- [ ] Support multiple AI providers
- [ ] Add conversation analytics
- [ ] Implement conversation archiving
