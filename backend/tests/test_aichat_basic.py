"""
Basic tests for AI Chat functionality.
"""
import pytest
from django.urls import reverse
from rest_framework import status
from aichat.models import ChatSession
from aichat.services import AIService


@pytest.mark.django_db
class TestChatSessionModel:
    """Test ChatSession model."""
    
    def test_create_chat_session(self):
        """Test creating a chat session."""
        session = ChatSession.objects.create()
        assert session.id is not None
        assert session.messages == []
        assert session.user is None
    
    def test_chat_session_with_user(self, user):
        """Test creating a chat session with a user."""
        session = ChatSession.objects.create(user=user)
        assert session.user == user
    
    def test_chat_session_messages(self):
        """Test storing messages in chat session."""
        session = ChatSession.objects.create()
        session.messages = [
            {"role": "user", "content": "Hello", "timestamp": "2024-01-01T00:00:00"},
            {"role": "assistant", "content": "Hi there!", "timestamp": "2024-01-01T00:00:01"}
        ]
        session.save()
        
        # Retrieve and verify
        session.refresh_from_db()
        assert len(session.messages) == 2
        assert session.messages[0]['role'] == 'user'
        assert session.messages[1]['role'] == 'assistant'


class TestAIService:
    """Test AIService class."""
    
    def test_mock_mode_default_response(self):
        """Test mock mode returns default response."""
        service = AIService(mode='mock')
        response = service.get_response("Hello")
        assert "Thank you for sharing" in response
        assert "not alone" in response
    
    def test_mock_mode_help_response(self):
        """Test mock mode returns help response for help keyword."""
        service = AIService(mode='mock')
        response = service.get_response("I need help")
        assert "National Domestic Violence Hotline" in response
        assert "1-800-799-7233" in response
    
    def test_mock_mode_emergency_response(self):
        """Test mock mode returns emergency response for emergency keyword."""
        service = AIService(mode='mock')
        response = service.get_response("This is an emergency")
        assert "911" in response
        assert "immediate danger" in response
    
    def test_mock_mode_safety_response(self):
        """Test mock mode returns safety response for safety keyword."""
        service = AIService(mode='mock')
        response = service.get_response("I need a safety plan")
        assert "safety plan" in response
        assert "Emergency contacts" in response


@pytest.mark.django_db
class TestChatEndpoint:
    """Test chat endpoint."""
    
    def test_chat_endpoint_anonymous(self, client):
        """Test chat endpoint works for anonymous users."""
        url = reverse('aichat:chat')
        data = {'message': 'Hello'}
        
        response = client.post(url, data, content_type='application/json')
        
        assert response.status_code == status.HTTP_200_OK
        assert 'session_id' in response.data
        assert 'response' in response.data
        assert 'message' in response.data
        assert response.data['message'] == 'Hello'
    
    def test_chat_endpoint_authenticated(self, authenticated_client):
        """Test chat endpoint works for authenticated users."""
        url = reverse('aichat:chat')
        data = {'message': 'I need help'}
        
        response = authenticated_client.post(url, data, content_type='application/json')
        
        assert response.status_code == status.HTTP_200_OK
        assert 'session_id' in response.data
        assert 'response' in response.data
    
    def test_chat_endpoint_with_session_id(self, client):
        """Test continuing a conversation with session_id."""
        url = reverse('aichat:chat')
        
        # First message
        data1 = {'message': 'Hello'}
        response1 = client.post(url, data1, content_type='application/json')
        session_id = response1.data['session_id']
        
        # Second message with session_id
        data2 = {'message': 'Tell me more', 'session_id': str(session_id)}
        response2 = client.post(url, data2, content_type='application/json')
        
        assert response2.status_code == status.HTTP_200_OK
        assert response2.data['session_id'] == session_id
        
        # Verify messages are stored
        session = ChatSession.objects.get(id=session_id)
        assert len(session.messages) == 4  # 2 user messages + 2 assistant responses
    
    def test_chat_endpoint_empty_message(self, client):
        """Test chat endpoint rejects empty message."""
        url = reverse('aichat:chat')
        data = {'message': ''}
        
        response = client.post(url, data, content_type='application/json')
        
        assert response.status_code == status.HTTP_400_BAD_REQUEST
    
    def test_chat_endpoint_missing_message(self, client):
        """Test chat endpoint rejects missing message."""
        url = reverse('aichat:chat')
        data = {}
        
        response = client.post(url, data, content_type='application/json')
        
        assert response.status_code == status.HTTP_400_BAD_REQUEST
    
    def test_chat_endpoint_invalid_session_id(self, client):
        """Test chat endpoint handles invalid session_id."""
        url = reverse('aichat:chat')
        data = {
            'message': 'Hello',
            'session_id': '00000000-0000-0000-0000-000000000000'
        }
        
        response = client.post(url, data, content_type='application/json')
        
        assert response.status_code == status.HTTP_404_NOT_FOUND
    
    def test_chat_endpoint_cross_user_access(self, authenticated_client, user, admin_user):
        """Test users cannot access other users' sessions."""
        # Create session for admin user
        session = ChatSession.objects.create(user=admin_user)
        
        # Try to access with regular user
        url = reverse('aichat:chat')
        data = {
            'message': 'Hello',
            'session_id': str(session.id)
        }
        
        response = authenticated_client.post(url, data, content_type='application/json')
        
        assert response.status_code == status.HTTP_403_FORBIDDEN
