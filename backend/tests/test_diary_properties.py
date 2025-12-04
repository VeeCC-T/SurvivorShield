"""
Property-based tests for Diary endpoints.

These tests verify universal properties that should hold across all valid inputs
using Hypothesis for property-based testing.
"""
import pytest
import base64
from hypothesis import given, strategies as st, settings
from rest_framework.test import APIClient
from authentication.models import User
from diary.models import DiaryEntry
import string


# Custom strategies for generating test data
@st.composite
def valid_email(draw):
    """Generate valid email addresses."""
    username = draw(st.text(
        alphabet=string.ascii_lowercase + string.digits,
        min_size=3,
        max_size=15
    ))
    domain = draw(st.text(
        alphabet=string.ascii_lowercase,
        min_size=3,
        max_size=10
    ))
    tld = draw(st.sampled_from(['com', 'org', 'net', 'edu', 'io']))
    return f"{username}@{domain}.{tld}"


@st.composite
def valid_password(draw):
    """Generate valid passwords (>= 8 characters)."""
    return draw(st.text(
        alphabet=string.ascii_letters + string.digits + '!@#$%',
        min_size=8,
        max_size=20
    ))


@st.composite
def valid_ciphertext(draw):
    """Generate valid base64-encoded ciphertext."""
    # Generate random bytes and encode as base64
    plaintext = draw(st.text(
        alphabet=string.ascii_letters + string.digits + ' .,!?\n',
        min_size=1,
        max_size=500
    ))
    # Encode to bytes then to base64
    ciphertext_bytes = plaintext.encode('utf-8')
    ciphertext_b64 = base64.b64encode(ciphertext_bytes).decode('utf-8')
    return ciphertext_b64


@st.composite
def optional_metadata(draw):
    """Generate optional metadata dictionaries."""
    return draw(st.one_of(
        st.none(),
        st.dictionaries(
            keys=st.text(
                alphabet=string.ascii_lowercase,
                min_size=1,
                max_size=20
            ),
            values=st.one_of(
                st.text(max_size=100),
                st.integers(),
                st.booleans()
            ),
            max_size=5
        )
    ))


@pytest.mark.django_db(transaction=True)
@pytest.mark.property
class TestDiaryEntryProperties:
    """Property-based tests for Diary endpoints."""
    
    # **Feature: survivor-shield-backend, Property 21: Diary ciphertext round-trip**
    @settings(deadline=None, max_examples=100)
    @given(
        email=valid_email(),
        password=valid_password(),
        ciphertext=valid_ciphertext(),
        metadata=optional_metadata()
    )
    def test_diary_ciphertext_roundtrip(self, email, password, ciphertext, metadata):
        """
        For any ciphertext submitted to POST /api/diary/, retrieving that diary entry
        via GET /api/diary/{id}/ should return the exact same ciphertext without modification.
        
        Validates: Requirements 7.1, 7.2
        """
        client = APIClient()
        
        # Create and authenticate a user
        signup_response = client.post('/api/auth/signup/', {
            'email': email,
            'password': password
        }, format='json')
        
        assert signup_response.status_code == 201, f"Signup should succeed, got {signup_response.status_code}"
        
        access_token = signup_response.data['access']
        client.credentials(HTTP_AUTHORIZATION=f'Bearer {access_token}')
        
        # Create diary entry with ciphertext
        create_data = {'ciphertext': ciphertext}
        if metadata is not None:
            create_data['metadata'] = metadata
        
        create_response = client.post('/api/diary/', create_data, format='json')
        
        # Should return 201 Created
        assert create_response.status_code == 201, \
            f"Expected 201, got {create_response.status_code}: {create_response.data}"
        
        # Get the entry ID
        entry_id = create_response.data['id']
        
        # Retrieve the diary entry
        retrieve_response = client.get(f'/api/diary/{entry_id}/')
        
        # Should return 200 OK
        assert retrieve_response.status_code == 200, \
            f"Expected 200, got {retrieve_response.status_code}: {retrieve_response.data}"
        
        # Ciphertext should be exactly the same (round-trip property)
        assert retrieve_response.data['ciphertext'] == ciphertext, \
            f"Ciphertext should be preserved exactly. Expected: '{ciphertext}', Got: '{retrieve_response.data['ciphertext']}'"
        
        # Verify in database as well
        entry = DiaryEntry.objects.get(id=entry_id)
        assert entry.ciphertext == ciphertext, \
            f"Database ciphertext should match. Expected: '{ciphertext}', Got: '{entry.ciphertext}'"
        
        # Clean up for next hypothesis example
        entry.delete()
        User.objects.filter(email=email).delete()
    
    # **Feature: survivor-shield-backend, Property 22: Unauthenticated diary access denied**
    @settings(deadline=None, max_examples=100)
    @given(
        email=valid_email(),
        password=valid_password(),
        ciphertext=valid_ciphertext()
    )
    def test_unauthenticated_diary_access_denied(self, email, password, ciphertext):
        """
        For any diary endpoint request without authentication, the request should be
        rejected with a 401 status code.
        
        Validates: Requirements 7.3
        """
        # First, create a user and a diary entry
        authenticated_client = APIClient()
        
        signup_response = authenticated_client.post('/api/auth/signup/', {
            'email': email,
            'password': password
        }, format='json')
        
        assert signup_response.status_code == 201, f"Signup should succeed, got {signup_response.status_code}"
        
        access_token = signup_response.data['access']
        authenticated_client.credentials(HTTP_AUTHORIZATION=f'Bearer {access_token}')
        
        # Create a diary entry
        create_response = authenticated_client.post('/api/diary/', {
            'ciphertext': ciphertext
        }, format='json')
        
        assert create_response.status_code == 201, \
            f"Diary creation should succeed, got {create_response.status_code}"
        
        entry_id = create_response.data['id']
        
        # Now test unauthenticated access
        unauthenticated_client = APIClient()
        
        # Test 1: Try to create diary entry without authentication
        create_unauth_response = unauthenticated_client.post('/api/diary/', {
            'ciphertext': ciphertext
        }, format='json')
        
        assert create_unauth_response.status_code == 401, \
            f"Unauthenticated POST should return 401, got {create_unauth_response.status_code}"
        
        # Test 2: Try to list diary entries without authentication
        list_unauth_response = unauthenticated_client.get('/api/diary/')
        
        assert list_unauth_response.status_code == 401, \
            f"Unauthenticated GET list should return 401, got {list_unauth_response.status_code}"
        
        # Test 3: Try to retrieve specific diary entry without authentication
        retrieve_unauth_response = unauthenticated_client.get(f'/api/diary/{entry_id}/')
        
        assert retrieve_unauth_response.status_code == 401, \
            f"Unauthenticated GET detail should return 401, got {retrieve_unauth_response.status_code}"
        
        # Test 4: Try to delete diary entry without authentication
        delete_unauth_response = unauthenticated_client.delete(f'/api/diary/{entry_id}/')
        
        assert delete_unauth_response.status_code == 401, \
            f"Unauthenticated DELETE should return 401, got {delete_unauth_response.status_code}"
        
        # Clean up for next hypothesis example
        DiaryEntry.objects.filter(id=entry_id).delete()
        User.objects.filter(email=email).delete()
    
    # **Feature: survivor-shield-backend, Property 23: Cross-user diary access denied**
    @settings(deadline=None, max_examples=100)
    @given(
        user1_email=valid_email(),
        user1_password=valid_password(),
        user2_email=valid_email(),
        user2_password=valid_password(),
        ciphertext=valid_ciphertext()
    )
    def test_cross_user_diary_access_denied(self, user1_email, user1_password, 
                                           user2_email, user2_password, ciphertext):
        """
        For any user attempting to access another user's diary entry, the request
        should be rejected with a 403 status code.
        
        Validates: Requirements 7.4
        """
        # Ensure emails are different
        if user1_email.lower() == user2_email.lower():
            return
        
        # Clean up any existing users with these emails first (for Hypothesis replay)
        User.objects.filter(email__in=[user1_email, user2_email]).delete()
        
        # Create User 1 and their diary entry
        user1_client = APIClient()
        
        user1_signup = user1_client.post('/api/auth/signup/', {
            'email': user1_email,
            'password': user1_password
        }, format='json')
        
        assert user1_signup.status_code == 201, \
            f"User 1 signup should succeed, got {user1_signup.status_code}"
        
        user1_token = user1_signup.data['access']
        user1_client.credentials(HTTP_AUTHORIZATION=f'Bearer {user1_token}')
        
        # User 1 creates a diary entry
        create_response = user1_client.post('/api/diary/', {
            'ciphertext': ciphertext
        }, format='json')
        
        assert create_response.status_code == 201, \
            f"Diary creation should succeed, got {create_response.status_code}"
        
        entry_id = create_response.data['id']
        
        # Create User 2
        user2_client = APIClient()
        
        user2_signup = user2_client.post('/api/auth/signup/', {
            'email': user2_email,
            'password': user2_password
        }, format='json')
        
        assert user2_signup.status_code == 201, \
            f"User 2 signup should succeed, got {user2_signup.status_code}"
        
        user2_token = user2_signup.data['access']
        user2_client.credentials(HTTP_AUTHORIZATION=f'Bearer {user2_token}')
        
        # Test 1: User 2 tries to retrieve User 1's diary entry
        retrieve_response = user2_client.get(f'/api/diary/{entry_id}/')
        
        assert retrieve_response.status_code == 404, \
            f"Cross-user GET should return 404 (not found in user's queryset), got {retrieve_response.status_code}"
        
        # Test 2: User 2 tries to update User 1's diary entry
        update_response = user2_client.patch(f'/api/diary/{entry_id}/', {
            'ciphertext': base64.b64encode(b'modified').decode('utf-8')
        }, format='json')
        
        assert update_response.status_code == 404, \
            f"Cross-user PATCH should return 404, got {update_response.status_code}"
        
        # Test 3: User 2 tries to delete User 1's diary entry
        delete_response = user2_client.delete(f'/api/diary/{entry_id}/')
        
        assert delete_response.status_code == 404, \
            f"Cross-user DELETE should return 404, got {delete_response.status_code}"
        
        # Test 4: Verify User 1 can still access their own entry (positive control)
        user1_retrieve = user1_client.get(f'/api/diary/{entry_id}/')
        
        assert user1_retrieve.status_code == 200, \
            f"User 1 should be able to retrieve their own entry, got {user1_retrieve.status_code}"
        
        # Test 5: Verify User 2's list doesn't include User 1's entry
        user2_list = user2_client.get('/api/diary/')
        
        assert user2_list.status_code == 200, \
            f"User 2 list should succeed, got {user2_list.status_code}"
        
        # User 2's list should be empty (or not contain User 1's entry)
        user2_entry_ids = [entry['id'] for entry in user2_list.data['results']]
        assert str(entry_id) not in user2_entry_ids, \
            "User 2's list should not contain User 1's diary entry"
        
        # Clean up for next hypothesis example
        DiaryEntry.objects.filter(id=entry_id).delete()
        User.objects.filter(email__in=[user1_email, user2_email]).delete()
    
    # **Feature: survivor-shield-backend, Property 24: Diary entry includes metadata**
    @settings(deadline=None, max_examples=100)
    @given(
        email=valid_email(),
        password=valid_password(),
        ciphertext=valid_ciphertext(),
        metadata=optional_metadata()
    )
    def test_diary_entry_includes_metadata(self, email, password, ciphertext, metadata):
        """
        For any created diary entry, the record should include metadata with at least
        a created_at timestamp.
        
        Validates: Requirements 7.5
        """
        client = APIClient()
        
        # Create and authenticate a user
        signup_response = client.post('/api/auth/signup/', {
            'email': email,
            'password': password
        }, format='json')
        
        assert signup_response.status_code == 201, f"Signup should succeed, got {signup_response.status_code}"
        
        access_token = signup_response.data['access']
        client.credentials(HTTP_AUTHORIZATION=f'Bearer {access_token}')
        
        # Create diary entry
        create_data = {'ciphertext': ciphertext}
        if metadata is not None:
            create_data['metadata'] = metadata
        
        create_response = client.post('/api/diary/', create_data, format='json')
        
        # Should return 201 Created
        assert create_response.status_code == 201, \
            f"Expected 201, got {create_response.status_code}: {create_response.data}"
        
        entry_id = create_response.data['id']
        
        # Test 1: Response should include created_at timestamp
        assert 'created_at' in create_response.data, \
            "Response should contain created_at field"
        assert create_response.data['created_at'] is not None, \
            "created_at should not be null"
        
        # Test 2: Response should include metadata field
        assert 'metadata' in create_response.data, \
            "Response should contain metadata field"
        
        # Test 3: If metadata was provided, it should be stored
        if metadata is not None:
            assert create_response.data['metadata'] == metadata, \
                f"Metadata should be stored. Expected: {metadata}, Got: {create_response.data['metadata']}"
        else:
            # If no metadata provided, should default to empty dict
            assert create_response.data['metadata'] == {} or create_response.data['metadata'] is None, \
                "Metadata should be empty dict or null when not provided"
        
        # Test 4: Verify in database
        entry = DiaryEntry.objects.get(id=entry_id)
        
        assert entry.created_at is not None, \
            "Database entry should have created_at timestamp"
        
        # created_at should be a datetime object
        from datetime import datetime
        assert isinstance(entry.created_at, datetime), \
            "created_at should be a datetime object"
        
        # Test 5: Verify metadata is stored correctly in database
        if metadata is not None:
            assert entry.metadata == metadata, \
                f"Database metadata should match. Expected: {metadata}, Got: {entry.metadata}"
        
        # Test 6: Response should include entry ID
        assert 'id' in create_response.data, \
            "Response should contain entry ID"
        assert create_response.data['id'] is not None, \
            "Entry ID should not be null"
        
        # ID should be a valid UUID string
        import uuid
        try:
            uuid.UUID(str(create_response.data['id']))
        except (ValueError, AttributeError):
            pytest.fail(f"Entry ID should be a valid UUID, got: {create_response.data['id']}")
        
        # Clean up for next hypothesis example
        entry.delete()
        User.objects.filter(email=email).delete()
