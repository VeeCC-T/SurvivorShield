"""
Tests for AI Chat rate limiting.
"""
import pytest
from django.urls import reverse
from django.core.cache import cache
from rest_framework import status


@pytest.mark.django_db
class TestRateLimiting:
    """Test rate limiting on chat endpoint."""
    
    def setup_method(self):
        """Clear cache before each test."""
        cache.clear()
    
    def test_rate_limit_enforcement(self, client):
        """Test that rate limiting is enforced after 10 requests."""
        url = reverse('aichat:chat')
        data = {'message': 'Hello'}
        
        # Make 10 requests (should all succeed)
        for i in range(10):
            response = client.post(url, data, content_type='application/json')
            assert response.status_code == status.HTTP_200_OK, f"Request {i+1} failed"
        
        # 11th request should be rate limited
        response = client.post(url, data, content_type='application/json')
        assert response.status_code == status.HTTP_429_TOO_MANY_REQUESTS
    
    def test_rate_limit_per_user(self, authenticated_client):
        """Test that rate limiting is enforced for authenticated users."""
        url = reverse('aichat:chat')
        data = {'message': 'Hello'}
        
        # Make 10 requests with authenticated client
        for i in range(10):
            response = authenticated_client.post(url, data, content_type='application/json')
            assert response.status_code == status.HTTP_200_OK
        
        # 11th request should be rate limited
        response = authenticated_client.post(url, data, content_type='application/json')
        assert response.status_code == status.HTTP_429_TOO_MANY_REQUESTS
