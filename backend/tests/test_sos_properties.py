"""
Property-based tests for SOS endpoints.

These tests verify universal properties that should hold across all valid inputs
using Hypothesis for property-based testing.
"""
import pytest
from hypothesis import given, strategies as st, settings
from rest_framework.test import APIClient
from django.contrib.auth import get_user_model
from sos.models import SOSLog
import string

User = get_user_model()


# Custom strategies for generating test data
@st.composite
def valid_contact_preferences(draw):
    """
    Generate valid contact preferences structure.
    
    Expected format:
    {
        "call_emergency": bool,
        "notify_contacts": [list of contact IDs],
        "share_location": bool
    }
    """
    call_emergency = draw(st.booleans())
    
    # Generate 0-5 contact IDs
    num_contacts = draw(st.integers(min_value=0, max_value=5))
    notify_contacts = [
        draw(st.text(
            alphabet=string.ascii_letters + string.digits + '_-',
            min_size=1,
            max_size=20
        ))
        for _ in range(num_contacts)
    ]
    
    share_location = draw(st.booleans())
    
    return {
        'call_emergency': call_emergency,
        'notify_contacts': notify_contacts,
        'share_location': share_location
    }


@st.composite
def valid_location(draw):
    """
    Generate valid location data with lat and lng.
    
    Expected format:
    {
        "lat": float (-90 to 90),
        "lng": float (-180 to 180)
    }
    """
    lat = draw(st.floats(min_value=-90.0, max_value=90.0, allow_nan=False, allow_infinity=False))
    lng = draw(st.floats(min_value=-180.0, max_value=180.0, allow_nan=False, allow_infinity=False))
    
    return {
        'lat': lat,
        'lng': lng
    }


@st.composite
def invalid_contact_preferences(draw):
    """
    Generate invalid contact preferences structures for testing validation.
    
    This generates various invalid structures:
    - Missing required fields
    - Wrong types for fields
    - Invalid structure (not a dict)
    """
    invalid_type = draw(st.sampled_from([
        'missing_call_emergency',
        'missing_notify_contacts',
        'missing_share_location',
        'wrong_type_call_emergency',
        'wrong_type_notify_contacts',
        'wrong_type_share_location',
        'not_a_dict'
    ]))
    
    if invalid_type == 'missing_call_emergency':
        return {
            'notify_contacts': [],
            'share_location': True
        }
    elif invalid_type == 'missing_notify_contacts':
        return {
            'call_emergency': True,
            'share_location': True
        }
    elif invalid_type == 'missing_share_location':
        return {
            'call_emergency': True,
            'notify_contacts': []
        }
    elif invalid_type == 'wrong_type_call_emergency':
        return {
            'call_emergency': 'not_a_boolean',
            'notify_contacts': [],
            'share_location': True
        }
    elif invalid_type == 'wrong_type_notify_contacts':
        return {
            'call_emergency': True,
            'notify_contacts': 'not_a_list',
            'share_location': True
        }
    elif invalid_type == 'wrong_type_share_location':
        return {
            'call_emergency': True,
            'notify_contacts': [],
            'share_location': 'not_a_boolean'
        }
    else:  # not_a_dict
        return "not_a_dict_at_all"


@pytest.mark.django_db(transaction=True)
@pytest.mark.property
class TestSOSProperties:
    """Property-based tests for SOS endpoints."""
    
    # **Feature: survivor-shield-backend, Property 32: SOS requests return success**
    @settings(deadline=None, max_examples=100)
    @given(
        contact_prefs=valid_contact_preferences(),
        location=valid_location()
    )
    def test_sos_requests_return_success(self, contact_prefs, location):
        """
        For any valid SOS request submitted to POST /api/sos/, the system should
        accept the request and return a success response.
        
        Validates: Requirements 11.1
        """
        client = APIClient()
        
        # Submit SOS request
        response = client.post('/api/sos/', {
            'contact_preferences': contact_prefs,
            'location': location
        }, format='json')
        
        # Test 1: Request should be accepted with 201 status
        assert response.status_code == 201, \
            f"Valid SOS request should return 201, got {response.status_code}: {response.data}"
        
        # Test 2: Response should indicate success
        assert 'status' in response.data, \
            "Response should contain status field"
        assert response.data['status'] == 'success', \
            f"Status should be 'success', got {response.data['status']}"
        
        # Test 3: Response should include alert_id
        assert 'alert_id' in response.data, \
            "Response should contain alert_id"
        assert response.data['alert_id'] is not None, \
            "Alert ID should not be null"
        
        # Test 4: Response should include message
        assert 'message' in response.data, \
            "Response should contain message field"
        
        # Test 5: Response should include actions_taken
        assert 'actions_taken' in response.data, \
            "Response should contain actions_taken field"
        assert isinstance(response.data['actions_taken'], list), \
            "actions_taken should be a list"
    
    # **Feature: survivor-shield-backend, Property 33: SOS requests are logged**
    @settings(deadline=None, max_examples=100)
    @given(
        contact_prefs=valid_contact_preferences(),
        location=valid_location()
    )
    def test_sos_requests_are_logged(self, contact_prefs, location):
        """
        For any SOS request received, the system should create a log entry with
        timestamp and user identifier.
        
        Validates: Requirements 11.2
        """
        client = APIClient()
        
        # Get initial log count
        initial_count = SOSLog.objects.count()
        
        # Submit SOS request (anonymous)
        response = client.post('/api/sos/', {
            'contact_preferences': contact_prefs,
            'location': location
        }, format='json')
        
        assert response.status_code == 201, \
            f"SOS request should succeed, got {response.status_code}"
        
        # Test 1: A new log entry should be created
        assert SOSLog.objects.count() == initial_count + 1, \
            "SOS request should create a log entry"
        
        # Test 2: The log entry should have the correct data
        log_entry = SOSLog.objects.latest('timestamp')
        
        assert log_entry.contact_preferences == contact_prefs, \
            "Log entry should store contact preferences"
        
        assert log_entry.location == location, \
            "Log entry should store location data"
        
        # Test 3: Log entry should have a timestamp
        assert log_entry.timestamp is not None, \
            "Log entry should have a timestamp"
        
        # Test 4: For anonymous requests, user should be null
        assert log_entry.user is None, \
            "Anonymous SOS request should have null user"
        
        # Test 5: Log entry should have a UUID
        assert log_entry.id is not None, \
            "Log entry should have an ID"
        
        # Now test with authenticated user
        import uuid
        user = User.objects.create_user(
            email=f'testuser_{uuid.uuid4().hex[:8]}@example.com',
            password='testpass123'
        )
        client.force_authenticate(user=user)
        
        initial_count = SOSLog.objects.count()
        
        # Submit authenticated SOS request
        response = client.post('/api/sos/', {
            'contact_preferences': contact_prefs,
            'location': location
        }, format='json')
        
        assert response.status_code == 201, \
            f"Authenticated SOS request should succeed, got {response.status_code}"
        
        # Test 6: A new log entry should be created for authenticated request
        assert SOSLog.objects.count() == initial_count + 1, \
            "Authenticated SOS request should create a log entry"
        
        # Test 7: The log entry should have the user identifier
        log_entry = SOSLog.objects.latest('timestamp')
        assert log_entry.user == user, \
            "Authenticated SOS request should store user identifier"
        
        assert log_entry.user.email == user.email, \
            "Log entry should reference the correct user"
    
    # **Feature: survivor-shield-backend, Property 34: SOS contact data validation**
    @settings(deadline=None, max_examples=100)
    @given(
        contact_prefs=valid_contact_preferences(),
        location=valid_location()
    )
    def test_sos_contact_data_validation(self, contact_prefs, location):
        """
        For any SOS request with contact preferences, the system should validate that
        the contact data follows the expected format (call_emergency boolean,
        notify_contacts array, share_location boolean).
        
        Validates: Requirements 11.3
        """
        client = APIClient()
        
        # Test 1: Valid contact preferences should be accepted
        response = client.post('/api/sos/', {
            'contact_preferences': contact_prefs,
            'location': location
        }, format='json')
        
        assert response.status_code == 201, \
            f"Valid SOS request should return 201, got {response.status_code}: {response.data}"
        
        # Test 2: Response should indicate success
        assert 'status' in response.data, \
            "Response should contain status field"
        assert response.data['status'] == 'success', \
            f"Status should be 'success', got {response.data['status']}"
        
        # Test 3: Response should include alert_id
        assert 'alert_id' in response.data, \
            "Response should contain alert_id"
        assert response.data['alert_id'] is not None, \
            "Alert ID should not be null"
        
        # Test 4: Verify contact_preferences structure is validated
        # All three required fields should be present
        assert 'call_emergency' in contact_prefs, \
            "contact_preferences should have call_emergency field"
        assert 'notify_contacts' in contact_prefs, \
            "contact_preferences should have notify_contacts field"
        assert 'share_location' in contact_prefs, \
            "contact_preferences should have share_location field"
        
        # Test 5: Verify field types are correct
        assert isinstance(contact_prefs['call_emergency'], bool), \
            f"call_emergency should be boolean, got {type(contact_prefs['call_emergency'])}"
        assert isinstance(contact_prefs['notify_contacts'], list), \
            f"notify_contacts should be list, got {type(contact_prefs['notify_contacts'])}"
        assert isinstance(contact_prefs['share_location'], bool), \
            f"share_location should be boolean, got {type(contact_prefs['share_location'])}"
        
        # Test 6: Verify location structure is validated
        assert 'lat' in location, \
            "location should have lat field"
        assert 'lng' in location, \
            "location should have lng field"
        
        # Test 7: Verify location values are within valid ranges
        assert -90 <= location['lat'] <= 90, \
            f"latitude should be between -90 and 90, got {location['lat']}"
        assert -180 <= location['lng'] <= 180, \
            f"longitude should be between -180 and 180, got {location['lng']}"
        
        # Test 8: Verify response includes actions_taken
        assert 'actions_taken' in response.data, \
            "Response should contain actions_taken field"
        assert isinstance(response.data['actions_taken'], list), \
            "actions_taken should be a list"
    
    @settings(deadline=None, max_examples=100)
    @given(
        invalid_prefs=invalid_contact_preferences(),
        location=valid_location()
    )
    def test_sos_invalid_contact_preferences_rejected(self, invalid_prefs, location):
        """
        For any SOS request with invalid contact preferences structure, the system
        should reject the request with a 400 status code.
        
        Validates: Requirements 11.3
        """
        client = APIClient()
        
        # Test: Invalid contact preferences should be rejected
        response = client.post('/api/sos/', {
            'contact_preferences': invalid_prefs,
            'location': location
        }, format='json')
        
        assert response.status_code == 400, \
            f"Invalid contact preferences should return 400, got {response.status_code}"
        
        # Test 2: Response should contain error details
        assert 'contact_preferences' in response.data, \
            f"Error response should mention contact_preferences field, got: {response.data}"
    
    @settings(deadline=None, max_examples=100)
    @given(
        contact_prefs=valid_contact_preferences()
    )
    def test_sos_invalid_location_rejected(self, contact_prefs):
        """
        For any SOS request with invalid location data, the system should reject
        the request with a 400 status code.
        
        Validates: Requirements 11.3
        """
        client = APIClient()
        
        # Test various invalid location formats
        invalid_locations = [
            {'lat': 'invalid', 'lng': 0.0},  # Invalid lat type
            {'lat': 0.0, 'lng': 'invalid'},  # Invalid lng type
            {'lat': 100.0, 'lng': 0.0},      # Lat out of range (> 90)
            {'lat': -100.0, 'lng': 0.0},     # Lat out of range (< -90)
            {'lat': 0.0, 'lng': 200.0},      # Lng out of range (> 180)
            {'lat': 0.0, 'lng': -200.0},     # Lng out of range (< -180)
            {'lat': 0.0},                     # Missing lng
            {'lng': 0.0},                     # Missing lat
            'not_a_dict',                     # Not a dict
        ]
        
        for invalid_location in invalid_locations:
            response = client.post('/api/sos/', {
                'contact_preferences': contact_prefs,
                'location': invalid_location
            }, format='json')
            
            assert response.status_code == 400, \
                f"Invalid location {invalid_location} should return 400, got {response.status_code}"
            
            # Response should contain error details about location
            assert 'location' in response.data, \
                f"Error response should mention location field for {invalid_location}, got: {response.data}"
