"""
Property-based tests for AI Chat service.

These tests verify universal properties that should hold across all valid inputs
using Hypothesis for property-based testing.
"""
import pytest
from hypothesis import given, strategies as st, settings
from unittest.mock import patch, MagicMock
from aichat.services import AIService
from aichat.models import ChatSession
from authentication.models import User
import string


# Custom strategies for generating test data
@st.composite
def chat_message(draw):
    """Generate chat messages with various content."""
    # Generate messages with different characteristics
    return draw(st.text(
        alphabet=string.ascii_letters + string.digits + string.punctuation + ' ',
        min_size=1,
        max_size=500
    ))


@st.composite
def conversation_history(draw):
    """Generate conversation history."""
    num_messages = draw(st.integers(min_value=0, max_value=10))
    messages = []
    for _ in range(num_messages):
        role = draw(st.sampled_from(['user', 'assistant']))
        content = draw(st.text(
            alphabet=string.ascii_letters + string.digits + ' ',
            min_size=1,
            max_size=100
        ))
        messages.append({"role": role, "content": content})
    return messages


@pytest.mark.django_db(transaction=True)
@pytest.mark.property
class TestAIChatProperties:
    """Property-based tests for AI Chat service."""
    
    # **Feature: survivor-shield-backend, Property 26: Mock AI mode returns without external calls**
    @settings(deadline=None, max_examples=100)
    @given(
        message=chat_message()
    )
    def test_mock_ai_mode_returns_without_external_calls(self, message):
        """
        For any message submitted to the AI service when AI_MODE=mock,
        the system should return a response without making external API calls.
        
        Validates: Requirements 9.2
        """
        # Create AI service in mock mode
        service = AIService(mode='mock')
        
        # Mock the _get_live_response method to ensure it's never called
        with patch.object(service, '_get_live_response') as mock_live:
            # Get response
            response = service.get_response(message)
            
            # Verify _get_live_response was never called
            mock_live.assert_not_called()
            
            # Response should be a non-empty string
            assert isinstance(response, str), "Response should be a string"
            assert len(response) > 0, "Response should not be empty"
            
            # Response should be one of the predefined mock responses
            mock_responses = list(AIService.MOCK_RESPONSES.values())
            assert response in mock_responses, "Response should be one of the predefined mock responses"
            
            # Verify response contains trauma-informed language
            # All mock responses should have supportive, empathetic content
            response_lower = response.lower()
            trauma_informed_indicators = [
                'support', 'help', 'safe', 'crisis', 'hotline',
                'feelings', 'valid', 'not alone', 'not your fault',
                'resources', 'emergency', 'contact'
            ]
            
            # At least one trauma-informed indicator should be present
            has_trauma_informed_content = any(
                indicator in response_lower for indicator in trauma_informed_indicators
            )
            assert has_trauma_informed_content, f"Response should contain trauma-informed language: {response}"
    
    # **Feature: survivor-shield-backend, Property 27: AI responses include trauma-informed prompts**
    @settings(deadline=None, max_examples=100)
    @given(
        message=chat_message(),
        history=conversation_history()
    )
    def test_ai_responses_include_trauma_informed_prompts(self, message, history):
        """
        For any AI chat request, the system message sent to the AI provider
        should include trauma-informed prompt templates.
        
        Validates: Requirements 9.4
        """
        # Create AI service in live mode with a mock API key
        with patch('aichat.services.settings') as mock_settings:
            mock_settings.AI_MODE = 'live'
            mock_settings.OPENAI_API_KEY = 'test-api-key'
            
            service = AIService(mode='live')
            
            # Mock the OpenAI client to capture the messages sent
            mock_client = MagicMock()
            mock_response = MagicMock()
            mock_response.choices = [MagicMock()]
            mock_response.choices[0].message.content = "Mock AI response"
            mock_client.chat.completions.create.return_value = mock_response
            
            # Create a mock OpenAI class that returns our mock client
            mock_openai_class = MagicMock(return_value=mock_client)
            
            # Patch the OpenAI import inside the _get_live_response method
            with patch.dict('sys.modules', {'openai': MagicMock(OpenAI=mock_openai_class)}):
                try:
                    # Get response
                    response = service._get_live_response(message, history)
                    
                    # Verify the OpenAI API was called
                    assert mock_client.chat.completions.create.called, "OpenAI API should be called"
                    
                    # Get the call arguments
                    call_kwargs = mock_client.chat.completions.create.call_args[1]
                    messages_sent = call_kwargs['messages']
                    
                    # Verify messages structure
                    assert isinstance(messages_sent, list), "Messages should be a list"
                    assert len(messages_sent) > 0, "Messages should not be empty"
                    
                    # First message should be the system prompt
                    system_message = messages_sent[0]
                    assert system_message['role'] == 'system', "First message should be system role"
                    assert 'content' in system_message, "System message should have content"
                    
                    # Verify the system message contains trauma-informed prompt
                    system_content = system_message['content']
                    assert system_content == AIService.TRAUMA_INFORMED_PROMPT, \
                        "System message should be the trauma-informed prompt"
                    
                    # Verify trauma-informed prompt contains required elements
                    prompt_lower = system_content.lower()
                    required_elements = [
                        'trauma',
                        'empathetic',
                        'non-judgmental',
                        'safety',
                        'empowerment',
                        'autonomy',
                        'resources',
                        'medical',
                        'legal',
                        'professional help'
                    ]
                    
                    for element in required_elements:
                        assert element in prompt_lower, \
                            f"Trauma-informed prompt should contain '{element}'"
                    
                    # Verify conversation history is included
                    if history:
                        # History messages should be in the messages array
                        for hist_msg in history:
                            # Find matching message in sent messages
                            found = any(
                                msg.get('role') == hist_msg['role'] and 
                                msg.get('content') == hist_msg['content']
                                for msg in messages_sent
                            )
                            assert found, f"History message should be included: {hist_msg}"
                    
                    # Verify current message is included as last user message
                    last_message = messages_sent[-1]
                    assert last_message['role'] == 'user', "Last message should be user role"
                    assert last_message['content'] == message, "Last message should be the current message"
                    
                    # Verify timeout is set (10 seconds as per requirements)
                    # Check if timeout was passed to OpenAI constructor
                    openai_init_kwargs = mock_openai_class.call_args[1] if mock_openai_class.call_args else {}
                    assert 'timeout' in openai_init_kwargs and openai_init_kwargs['timeout'] == 10.0, \
                        "OpenAI client should be initialized with 10-second timeout"
                    
                except ImportError:
                    # OpenAI library not installed - this is acceptable for this test
                    # The test verifies the structure, not the actual API call
                    pytest.skip("OpenAI library not installed")
    
    @settings(deadline=None, max_examples=100)
    @given(
        message=chat_message()
    )
    def test_mock_mode_response_consistency(self, message):
        """
        For any message, mock mode should return consistent responses
        based on keyword matching.
        
        This is an additional property test to verify mock mode behavior.
        """
        service = AIService(mode='mock')
        
        # Get response twice for the same message
        response1 = service.get_response(message)
        response2 = service.get_response(message)
        
        # Responses should be identical for the same input
        assert response1 == response2, "Mock mode should return consistent responses"
        
        # Verify response is deterministic based on keywords
        message_lower = message.lower()
        
        if 'help' in message_lower:
            assert response1 == AIService.MOCK_RESPONSES['help']
        elif 'emergency' in message_lower or 'danger' in message_lower or 'crisis' in message_lower:
            assert response1 == AIService.MOCK_RESPONSES['emergency']
        elif 'safe' in message_lower or 'safety' in message_lower or 'plan' in message_lower:
            assert response1 == AIService.MOCK_RESPONSES['safe']
        else:
            assert response1 == AIService.MOCK_RESPONSES['default']
    
    @settings(deadline=None, max_examples=100)
    @given(
        message=chat_message()
    )
    def test_ai_service_mode_fallback(self, message):
        """
        For any message, if live mode is configured but API key is missing,
        the service should fall back to mock mode.
        
        This verifies the safety mechanism in the AI service.
        """
        # Create service in live mode without API key
        with patch('aichat.services.settings') as mock_settings:
            mock_settings.AI_MODE = 'live'
            mock_settings.OPENAI_API_KEY = None
            
            service = AIService(mode='live')
            
            # Service should have fallen back to mock mode
            assert service.mode == 'mock', "Service should fall back to mock mode when API key is missing"
            
            # Response should work without external calls
            response = service.get_response(message)
            
            assert isinstance(response, str), "Response should be a string"
            assert len(response) > 0, "Response should not be empty"
    
    # **Feature: survivor-shield-backend, Property 28: Chat messages stored as JSON**
    @settings(deadline=None, max_examples=100)
    @given(
        message=chat_message()
    )
    def test_chat_messages_stored_as_json(self, message):
        """
        For any chat session, the messages field should be stored as valid JSON
        containing role, content, and timestamp for each message.
        
        Validates: Requirements 9.6
        """
        # Create a fresh client for this test
        from rest_framework.test import APIClient
        from django.core.cache import cache
        from hypothesis import assume
        
        # Clear rate limiting cache to avoid throttling across test iterations
        cache.clear()
        
        client = APIClient()
        
        # The serializer trims whitespace and rejects empty messages
        # This is correct behavior - we only test valid messages
        expected_message = message.strip()
        assume(len(expected_message) > 0)  # Skip whitespace-only messages
        
        # Send a chat message
        response = client.post('/api/ai/chat/', {
            'message': message
        }, format='json')
        
        # Request should succeed
        assert response.status_code == 200, f"Chat request should succeed: {response.data}"
        
        # Get session ID from response
        session_id = response.data.get('session_id')
        assert session_id is not None, "Response should include session_id"
        
        # Retrieve the chat session from database
        chat_session = ChatSession.objects.get(id=session_id)
        
        # Verify messages field is a list
        assert isinstance(chat_session.messages, list), "Messages should be stored as a list"
        
        # Should have at least 2 messages (user message + assistant response)
        assert len(chat_session.messages) >= 2, "Session should have at least user and assistant messages"
        
        # Verify each message has required fields
        for msg in chat_session.messages:
            # Each message should be a dictionary
            assert isinstance(msg, dict), "Each message should be a dictionary"
            
            # Required fields: role, content, timestamp
            assert 'role' in msg, "Message should have 'role' field"
            assert 'content' in msg, "Message should have 'content' field"
            assert 'timestamp' in msg, "Message should have 'timestamp' field"
            
            # Verify role is valid
            assert msg['role'] in ['user', 'assistant'], \
                f"Role should be 'user' or 'assistant', got: {msg['role']}"
            
            # Verify content is a string
            assert isinstance(msg['content'], str), "Content should be a string"
            assert len(msg['content']) > 0, "Content should not be empty"
            
            # Verify timestamp is a string (ISO format)
            assert isinstance(msg['timestamp'], str), "Timestamp should be a string"
            assert len(msg['timestamp']) > 0, "Timestamp should not be empty"
        
        # Verify the user message is stored correctly
        user_messages = [msg for msg in chat_session.messages if msg['role'] == 'user']
        assert len(user_messages) >= 1, "Should have at least one user message"
        
        # The last user message should match the input (after trimming)
        last_user_message = user_messages[-1]
        assert last_user_message['content'] == expected_message, \
            "Stored user message should match the input message (trimmed)"
        
        # Verify the assistant message is stored
        assistant_messages = [msg for msg in chat_session.messages if msg['role'] == 'assistant']
        assert len(assistant_messages) >= 1, "Should have at least one assistant message"
        
        # Assistant message should not be empty
        last_assistant_message = assistant_messages[-1]
        assert len(last_assistant_message['content']) > 0, \
            "Assistant message should not be empty"
        
        # Verify messages are stored in order (user, then assistant)
        if len(chat_session.messages) >= 2:
            # Last two messages should be user then assistant
            assert chat_session.messages[-2]['role'] == 'user', \
                "Second to last message should be from user"
            assert chat_session.messages[-1]['role'] == 'assistant', \
                "Last message should be from assistant"
        
        # Test continuation of conversation
        # Clear cache again to avoid rate limiting
        cache.clear()
        
        # Send another message to the same session
        response2 = client.post('/api/ai/chat/', {
            'message': message,
            'session_id': str(session_id)
        }, format='json')
        
        assert response2.status_code == 200, "Continuation should succeed"
        
        # Reload the session
        chat_session.refresh_from_db()
        
        # Should now have at least 4 messages (2 exchanges)
        assert len(chat_session.messages) >= 4, \
            "Session should accumulate messages across multiple requests"
        
        # All messages should still have required structure
        for msg in chat_session.messages:
            assert 'role' in msg and 'content' in msg and 'timestamp' in msg, \
                "All messages should maintain required structure"
