"""
Property-based tests for SafetyPlan endpoints.

These tests verify universal properties that should hold across all valid inputs
using Hypothesis for property-based testing.
"""
import pytest
from hypothesis import given, strategies as st, settings
from rest_framework.test import APIClient
from authentication.models import User
from safetyplan.models import SafetyPlan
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
def valid_emergency_contact(draw):
    """Generate a valid emergency contact object."""
    name = draw(st.text(
        alphabet=string.ascii_letters + ' ',
        min_size=1,
        max_size=50
    ))
    phone = draw(st.text(
        alphabet=string.digits + '-() ',
        min_size=7,
        max_size=20
    ))
    relationship = draw(st.sampled_from([
        'Friend', 'Family', 'Partner', 'Therapist', 'Counselor', 'Sibling', 'Parent'
    ]))
    return {
        'name': name,
        'phone': phone,
        'relationship': relationship
    }


@st.composite
def valid_safety_plan_content(draw):
    """Generate valid safety plan JSON content."""
    # Generate emergency contacts (0-5 contacts)
    num_contacts = draw(st.integers(min_value=0, max_value=5))
    emergency_contacts = [draw(valid_emergency_contact()) for _ in range(num_contacts)]
    
    # Generate safe places (0-10 places)
    safe_places = draw(st.lists(
        st.text(
            alphabet=string.ascii_letters + ' ',
            min_size=1,
            max_size=50
        ),
        min_size=0,
        max_size=10
    ))
    
    # Generate warning signs (0-10 signs)
    warning_signs = draw(st.lists(
        st.text(
            alphabet=string.ascii_letters + ' ',
            min_size=1,
            max_size=100
        ),
        min_size=0,
        max_size=10
    ))
    
    # Generate coping strategies (0-10 strategies)
    coping_strategies = draw(st.lists(
        st.text(
            alphabet=string.ascii_letters + ' ',
            min_size=1,
            max_size=100
        ),
        min_size=0,
        max_size=10
    ))
    
    # Generate reasons to live (0-10 reasons)
    reasons_to_live = draw(st.lists(
        st.text(
            alphabet=string.ascii_letters + ' ',
            min_size=1,
            max_size=100
        ),
        min_size=0,
        max_size=10
    ))
    
    return {
        'emergency_contacts': emergency_contacts,
        'safe_places': safe_places,
        'warning_signs': warning_signs,
        'coping_strategies': coping_strategies,
        'reasons_to_live': reasons_to_live
    }


@pytest.mark.django_db(transaction=True)
@pytest.mark.property
class TestSafetyPlanProperties:
    """Property-based tests for SafetyPlan endpoints."""
    
    # **Feature: survivor-shield-backend, Property 29: Safety plan creation stores JSON**
    @settings(deadline=None, max_examples=100)
    @given(
        email=valid_email(),
        password=valid_password(),
        plan_content=valid_safety_plan_content()
    )
    def test_safety_plan_creation_stores_json(self, email, password, plan_content):
        """
        For any valid safety plan content submitted to POST /api/safetyplan/, the system
        should create a SafetyPlan record with content stored as valid JSON.
        
        Validates: Requirements 10.1, 10.2
        """
        client = APIClient()
        
        # Create and authenticate a user
        signup_response = client.post('/api/auth/signup/', {
            'email': email,
            'password': password
        }, format='json')
        
        assert signup_response.status_code == 201, \
            f"Signup should succeed, got {signup_response.status_code}"
        
        access_token = signup_response.data['access']
        client.credentials(HTTP_AUTHORIZATION=f'Bearer {access_token}')
        
        # Create safety plan
        create_response = client.post('/api/safetyplan/', {
            'json_content': plan_content
        }, format='json')
        
        # Should return 201 Created
        assert create_response.status_code == 201, \
            f"Expected 201, got {create_response.status_code}: {create_response.data}"
        
        plan_id = create_response.data['id']
        
        # Test 1: Response should include the plan ID
        assert 'id' in create_response.data, \
            "Response should contain plan ID"
        assert create_response.data['id'] is not None, \
            "Plan ID should not be null"
        
        # Test 2: Response should include json_content
        assert 'json_content' in create_response.data, \
            "Response should contain json_content field"
        
        # Test 3: json_content should match what was submitted
        assert create_response.data['json_content'] == plan_content, \
            f"JSON content should be stored exactly. Expected: {plan_content}, Got: {create_response.data['json_content']}"
        
        # Test 4: Verify in database
        plan = SafetyPlan.objects.get(id=plan_id)
        
        assert plan.json_content == plan_content, \
            f"Database JSON content should match. Expected: {plan_content}, Got: {plan.json_content}"
        
        # Test 5: JSON content should be a dict (not a string)
        assert isinstance(plan.json_content, dict), \
            f"JSON content should be stored as dict, got {type(plan.json_content)}"
        
        # Test 6: All required fields should be present in stored JSON
        required_fields = ['emergency_contacts', 'safe_places', 'warning_signs', 
                          'coping_strategies', 'reasons_to_live']
        for field in required_fields:
            assert field in plan.json_content, \
                f"Required field '{field}' should be in stored JSON"
        
        # Test 7: Response should include timestamps
        assert 'created_at' in create_response.data, \
            "Response should contain created_at timestamp"
        assert 'updated_at' in create_response.data, \
            "Response should contain updated_at timestamp"
        
        # Test 8: Verify timestamps in database
        assert plan.created_at is not None, \
            "Database entry should have created_at timestamp"
        assert plan.updated_at is not None, \
            "Database entry should have updated_at timestamp"
        
        # Test 9: Verify ID is a valid UUID
        import uuid
        try:
            uuid.UUID(str(plan_id))
        except (ValueError, AttributeError):
            pytest.fail(f"Plan ID should be a valid UUID, got: {plan_id}")
        
        # Clean up for next hypothesis example
        plan.delete()
        User.objects.filter(email=email).delete()
    
    # **Feature: survivor-shield-backend, Property 30: Safety plans isolated by user**
    @settings(deadline=None, max_examples=100)
    @given(
        user1_email=valid_email(),
        user1_password=valid_password(),
        user2_email=valid_email(),
        user2_password=valid_password(),
        plan_content=valid_safety_plan_content()
    )
    def test_safety_plans_isolated_by_user(self, user1_email, user1_password,
                                          user2_email, user2_password, plan_content):
        """
        For any user requesting their safety plans, the response should include only
        SafetyPlan records where the user field matches the authenticated user.
        
        Validates: Requirements 10.3
        """
        # Ensure emails are different
        if user1_email.lower() == user2_email.lower():
            return
        
        # Clean up any existing users with these emails first (for Hypothesis replay)
        User.objects.filter(email__in=[user1_email, user2_email]).delete()
        
        # Create User 1 and their safety plan
        user1_client = APIClient()
        
        user1_signup = user1_client.post('/api/auth/signup/', {
            'email': user1_email,
            'password': user1_password
        }, format='json')
        
        assert user1_signup.status_code == 201, \
            f"User 1 signup should succeed, got {user1_signup.status_code}"
        
        user1_token = user1_signup.data['access']
        user1_client.credentials(HTTP_AUTHORIZATION=f'Bearer {user1_token}')
        
        # User 1 creates a safety plan
        create_response = user1_client.post('/api/safetyplan/', {
            'json_content': plan_content
        }, format='json')
        
        assert create_response.status_code == 201, \
            f"Safety plan creation should succeed, got {create_response.status_code}"
        
        plan_id = create_response.data['id']
        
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
        
        # Test 1: User 2 tries to retrieve User 1's safety plan
        retrieve_response = user2_client.get(f'/api/safetyplan/{plan_id}/')
        
        assert retrieve_response.status_code == 404, \
            f"Cross-user GET should return 404 (not found in user's queryset), got {retrieve_response.status_code}"
        
        # Test 2: User 2 tries to update User 1's safety plan
        update_response = user2_client.patch(f'/api/safetyplan/{plan_id}/', {
            'json_content': plan_content
        }, format='json')
        
        assert update_response.status_code == 404, \
            f"Cross-user PATCH should return 404, got {update_response.status_code}"
        
        # Test 3: User 2 tries to delete User 1's safety plan
        delete_response = user2_client.delete(f'/api/safetyplan/{plan_id}/')
        
        assert delete_response.status_code == 404, \
            f"Cross-user DELETE should return 404, got {delete_response.status_code}"
        
        # Test 4: Verify User 1 can still access their own plan (positive control)
        user1_retrieve = user1_client.get(f'/api/safetyplan/{plan_id}/')
        
        assert user1_retrieve.status_code == 200, \
            f"User 1 should be able to retrieve their own plan, got {user1_retrieve.status_code}"
        
        # Test 5: Verify User 2's list doesn't include User 1's plan
        user2_list = user2_client.get('/api/safetyplan/')
        
        assert user2_list.status_code == 200, \
            f"User 2 list should succeed, got {user2_list.status_code}"
        
        # User 2's list should be empty (or not contain User 1's plan)
        user2_plan_ids = [plan['id'] for plan in user2_list.data['results']]
        assert str(plan_id) not in user2_plan_ids, \
            "User 2's list should not contain User 1's safety plan"
        
        # Test 6: Verify User 1's list includes their own plan
        user1_list = user1_client.get('/api/safetyplan/')
        
        assert user1_list.status_code == 200, \
            f"User 1 list should succeed, got {user1_list.status_code}"
        
        user1_plan_ids = [plan['id'] for plan in user1_list.data['results']]
        assert str(plan_id) in user1_plan_ids, \
            "User 1's list should contain their own safety plan"
        
        # Test 7: Verify the plan in database is associated with User 1
        plan = SafetyPlan.objects.get(id=plan_id)
        user1_obj = User.objects.get(email=user1_email)
        
        assert plan.user == user1_obj, \
            f"Plan should be associated with User 1, got user: {plan.user}"
        
        # Clean up for next hypothesis example
        SafetyPlan.objects.filter(id=plan_id).delete()
        User.objects.filter(email__in=[user1_email, user2_email]).delete()
    
    # **Feature: survivor-shield-backend, Property 31: Unauthenticated safety plan access denied**
    @settings(deadline=None, max_examples=100)
    @given(
        email=valid_email(),
        password=valid_password(),
        plan_content=valid_safety_plan_content()
    )
    def test_unauthenticated_safety_plan_access_denied(self, email, password, plan_content):
        """
        For any safety plan endpoint request without authentication, the request should
        be rejected with a 401 status code.
        
        Validates: Requirements 10.4
        """
        # First, create a user and a safety plan
        authenticated_client = APIClient()
        
        signup_response = authenticated_client.post('/api/auth/signup/', {
            'email': email,
            'password': password
        }, format='json')
        
        assert signup_response.status_code == 201, \
            f"Signup should succeed, got {signup_response.status_code}"
        
        access_token = signup_response.data['access']
        authenticated_client.credentials(HTTP_AUTHORIZATION=f'Bearer {access_token}')
        
        # Create a safety plan
        create_response = authenticated_client.post('/api/safetyplan/', {
            'json_content': plan_content
        }, format='json')
        
        assert create_response.status_code == 201, \
            f"Safety plan creation should succeed, got {create_response.status_code}"
        
        plan_id = create_response.data['id']
        
        # Now test unauthenticated access
        unauthenticated_client = APIClient()
        
        # Test 1: Try to create safety plan without authentication
        create_unauth_response = unauthenticated_client.post('/api/safetyplan/', {
            'json_content': plan_content
        }, format='json')
        
        assert create_unauth_response.status_code == 401, \
            f"Unauthenticated POST should return 401, got {create_unauth_response.status_code}"
        
        # Test 2: Try to list safety plans without authentication
        list_unauth_response = unauthenticated_client.get('/api/safetyplan/')
        
        assert list_unauth_response.status_code == 401, \
            f"Unauthenticated GET list should return 401, got {list_unauth_response.status_code}"
        
        # Test 3: Try to retrieve specific safety plan without authentication
        retrieve_unauth_response = unauthenticated_client.get(f'/api/safetyplan/{plan_id}/')
        
        assert retrieve_unauth_response.status_code == 401, \
            f"Unauthenticated GET detail should return 401, got {retrieve_unauth_response.status_code}"
        
        # Test 4: Try to update safety plan without authentication
        update_unauth_response = unauthenticated_client.patch(f'/api/safetyplan/{plan_id}/', {
            'json_content': plan_content
        }, format='json')
        
        assert update_unauth_response.status_code == 401, \
            f"Unauthenticated PATCH should return 401, got {update_unauth_response.status_code}"
        
        # Test 5: Try to delete safety plan without authentication
        delete_unauth_response = unauthenticated_client.delete(f'/api/safetyplan/{plan_id}/')
        
        assert delete_unauth_response.status_code == 401, \
            f"Unauthenticated DELETE should return 401, got {delete_unauth_response.status_code}"
        
        # Test 6: Verify authenticated user can still access their plan (positive control)
        auth_retrieve = authenticated_client.get(f'/api/safetyplan/{plan_id}/')
        
        assert auth_retrieve.status_code == 200, \
            f"Authenticated user should be able to retrieve their plan, got {auth_retrieve.status_code}"
        
        # Clean up for next hypothesis example
        SafetyPlan.objects.filter(id=plan_id).delete()
        User.objects.filter(email=email).delete()
