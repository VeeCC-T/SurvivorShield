"""
Basic tests for SOS functionality.

These tests verify the core SOS alert functionality works correctly.
"""
import pytest
from django.urls import reverse
from rest_framework import status
from sos.models import SOSLog


@pytest.mark.django_db
class TestSOSBasic:
    """Basic tests for SOS alert endpoint."""
    
    def test_sos_endpoint_exists(self, client):
        """Test that the SOS endpoint is accessible."""
        url = reverse('sos-alert')
        response = client.post(url, {}, format='json')
        # Should return 400 for invalid data, not 404
        assert response.status_code != status.HTTP_404_NOT_FOUND
    
    def test_sos_alert_with_valid_data(self, client):
        """Test creating an SOS alert with valid data."""
        import json
        url = reverse('sos-alert')
        data = {
            'contact_preferences': {
                'call_emergency': True,
                'notify_contacts': ['contact1', 'contact2'],
                'share_location': True
            },
            'location': {
                'lat': 37.7749,
                'lng': -122.4194
            }
        }
        
        response = client.post(
            url, 
            json.dumps(data),
            content_type='application/json'
        )
        
        if response.status_code != status.HTTP_201_CREATED:
            print(f"Response data: {response.data}")
        
        assert response.status_code == status.HTTP_201_CREATED
        assert 'status' in response.data
        assert response.data['status'] == 'success'
        assert 'alert_id' in response.data
        
        # Verify SOSLog was created
        assert SOSLog.objects.count() == 1
        sos_log = SOSLog.objects.first()
        assert sos_log.contact_preferences == data['contact_preferences']
        assert sos_log.location == data['location']
        assert sos_log.user is None  # Anonymous request
    
    def test_sos_alert_authenticated_user(self, authenticated_client, user):
        """Test creating an SOS alert as authenticated user."""
        import json
        url = reverse('sos-alert')
        data = {
            'contact_preferences': {
                'call_emergency': False,
                'notify_contacts': [],
                'share_location': False
            },
            'location': {
                'lat': 40.7128,
                'lng': -74.0060
            }
        }
        
        response = authenticated_client.post(
            url,
            json.dumps(data),
            content_type='application/json'
        )
        
        assert response.status_code == status.HTTP_201_CREATED
        
        # Verify SOSLog was created with user
        sos_log = SOSLog.objects.first()
        assert sos_log.user == user
    
    def test_sos_alert_missing_contact_preferences(self, client):
        """Test that missing contact_preferences returns validation error."""
        url = reverse('sos-alert')
        data = {
            'location': {
                'lat': 37.7749,
                'lng': -122.4194
            }
        }
        
        response = client.post(url, data, format='json')
        
        assert response.status_code == status.HTTP_400_BAD_REQUEST
        assert 'contact_preferences' in response.data
    
    def test_sos_alert_missing_location(self, client):
        """Test that missing location returns validation error."""
        url = reverse('sos-alert')
        data = {
            'contact_preferences': {
                'call_emergency': True,
                'notify_contacts': [],
                'share_location': True
            }
        }
        
        response = client.post(url, data, format='json')
        
        assert response.status_code == status.HTTP_400_BAD_REQUEST
        assert 'location' in response.data
    
    def test_sos_alert_invalid_contact_preferences_structure(self, client):
        """Test that invalid contact_preferences structure returns error."""
        url = reverse('sos-alert')
        data = {
            'contact_preferences': {
                'call_emergency': True,
                # Missing notify_contacts and share_location
            },
            'location': {
                'lat': 37.7749,
                'lng': -122.4194
            }
        }
        
        response = client.post(url, data, format='json')
        
        assert response.status_code == status.HTTP_400_BAD_REQUEST
    
    def test_sos_alert_invalid_location_format(self, client):
        """Test that invalid location format returns error."""
        url = reverse('sos-alert')
        data = {
            'contact_preferences': {
                'call_emergency': True,
                'notify_contacts': [],
                'share_location': True
            },
            'location': {
                'lat': 'invalid',
                'lng': -122.4194
            }
        }
        
        response = client.post(url, data, format='json')
        
        assert response.status_code == status.HTTP_400_BAD_REQUEST
    
    def test_sos_alert_latitude_out_of_range(self, client):
        """Test that latitude out of range returns error."""
        url = reverse('sos-alert')
        data = {
            'contact_preferences': {
                'call_emergency': True,
                'notify_contacts': [],
                'share_location': True
            },
            'location': {
                'lat': 100.0,  # Invalid: > 90
                'lng': -122.4194
            }
        }
        
        response = client.post(url, data, format='json')
        
        assert response.status_code == status.HTTP_400_BAD_REQUEST
    
    def test_sos_alert_longitude_out_of_range(self, client):
        """Test that longitude out of range returns error."""
        url = reverse('sos-alert')
        data = {
            'contact_preferences': {
                'call_emergency': True,
                'notify_contacts': [],
                'share_location': True
            },
            'location': {
                'lat': 37.7749,
                'lng': 200.0  # Invalid: > 180
            }
        }
        
        response = client.post(url, data, format='json')
        
        assert response.status_code == status.HTTP_400_BAD_REQUEST
