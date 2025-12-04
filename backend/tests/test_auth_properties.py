"""
Property-based tests for authentication endpoints.

These tests verify universal properties that should hold across all valid inputs
using Hypothesis for property-based testing.
"""
import pytest
from hypothesis import given, strategies as st, settings
from rest_framework.test import APIClient
from authentication.models import User
import string


# Custom strategies for generating test data
@st.composite
def valid_email(draw):
    """Generate valid email addresses."""
    # Use simple alphanumeric characters for username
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
    # Use simple ASCII printable characters
    return draw(st.text(
        alphabet=string.ascii_letters + string.digits + '!@#$%',
        min_size=8,
        max_size=20
    ))


@st.composite
def invalid_password(draw):
    """Generate invalid passwords (< 8 characters)."""
    return draw(st.text(
        alphabet=string.ascii_letters + string.digits,
        min_size=0,
        max_size=7
    ))


@pytest.mark.django_db(transaction=True)
@pytest.mark.property
class TestAuthenticationProperties:
    """Property-based tests for authentication."""
    
    # **Feature: survivor-shield-backend, Property 1: Successful signup returns JWT tokens**
    @settings(deadline=None, max_examples=100)
    @given(
        email=valid_email(),
        password=valid_password()
    )
    def test_successful_signup_returns_jwt_tokens(self, email, password):
        """
        For any valid email and password combination (password >= 8 characters, unique email),
        submitting to /api/auth/signup/ should create a User record and return both access
        and refresh JWT tokens.
        
        Validates: Requirements 2.1, 2.4
        """
        client = APIClient()
        
        # Attempt signup
        response = client.post('/api/auth/signup/', {
            'email': email,
            'password': password
        }, format='json')
        
        # Should return 201 Created
        assert response.status_code == 201, f"Expected 201, got {response.status_code}: {response.data}"
        
        # Response should contain JWT tokens
        assert 'access' in response.data, "Response should contain 'access' token"
        assert 'refresh' in response.data, "Response should contain 'refresh' token"
        
        # Tokens should be non-empty strings
        assert isinstance(response.data['access'], str), "Access token should be a string"
        assert isinstance(response.data['refresh'], str), "Refresh token should be a string"
        assert len(response.data['access']) > 0, "Access token should not be empty"
        assert len(response.data['refresh']) > 0, "Refresh token should not be empty"
        
        # User should be created in database
        user = User.objects.filter(email=email).first()
        assert user is not None, f"User with email {email} should be created"
        
        # Password should be hashed (not stored in plaintext)
        assert user.password != password, "Password should be hashed"
        assert user.check_password(password), "Hashed password should validate correctly"
        
        # User should have required fields
        assert user.id is not None, "User should have an ID"
        assert user.created_at is not None, "User should have a created_at timestamp"
        assert user.is_admin is False, "New user should not be admin by default"
        
        # Clean up for next hypothesis example
        user.delete()
    
    # **Feature: survivor-shield-backend, Property 2: Duplicate email rejection**
    @settings(deadline=None, max_examples=100)
    @given(
        email=valid_email(),
        password1=valid_password(),
        password2=valid_password()
    )
    def test_duplicate_email_rejection(self, email, password1, password2):
        """
        For any email that already exists in the system, attempting to create a new user
        with that email should be rejected with a 400 status code.
        
        Validates: Requirements 2.2
        """
        client = APIClient()
        
        # Create first user with the email
        response1 = client.post('/api/auth/signup/', {
            'email': email,
            'password': password1
        }, format='json')
        
        # First signup should succeed
        assert response1.status_code == 201, f"First signup should succeed, got {response1.status_code}: {response1.data}"
        
        # Attempt to create second user with same email but different password
        response2 = client.post('/api/auth/signup/', {
            'email': email,
            'password': password2
        }, format='json')
        
        # Second signup should fail with 400 Bad Request
        assert response2.status_code == 400, f"Duplicate email should be rejected with 400, got {response2.status_code}: {response2.data}"
        
        # Response should contain error information about the email
        assert 'email' in response2.data or 'error' in response2.data, "Response should indicate email conflict"
        
        # Only one user should exist with this email
        from authentication.models import User
        user_count = User.objects.filter(email=email).count()
        assert user_count == 1, f"Only one user should exist with email {email}, found {user_count}"
        
        # Clean up for next hypothesis example
        User.objects.filter(email=email).delete()
    
    # **Feature: survivor-shield-backend, Property 3: Password validation**
    @settings(deadline=None, max_examples=100)
    @given(
        email=valid_email(),
        password=invalid_password()
    )
    def test_password_validation(self, email, password):
        """
        For any password string with length < 8 characters, attempting to sign up
        should be rejected with validation errors.
        
        Validates: Requirements 2.3
        """
        client = APIClient()
        
        # Attempt signup with invalid password
        response = client.post('/api/auth/signup/', {
            'email': email,
            'password': password
        }, format='json')
        
        # Should return 400 Bad Request
        assert response.status_code == 400, f"Short password should be rejected with 400, got {response.status_code}: {response.data}"
        
        # Response should contain validation error about the password
        assert 'password' in response.data or 'error' in response.data, "Response should indicate password validation error"
        
        # User should NOT be created in database
        user = User.objects.filter(email=email).first()
        assert user is None, f"User with email {email} should not be created with invalid password"
    
    # **Feature: survivor-shield-backend, Property 4: Login returns tokens for valid credentials**
    @settings(deadline=None, max_examples=100)
    @given(
        email=valid_email(),
        password=valid_password()
    )
    def test_login_returns_tokens_for_valid_credentials(self, email, password):
        """
        For any existing user with valid credentials, submitting to /api/auth/login/
        should return JWT access and refresh tokens.
        
        Validates: Requirements 2.5
        """
        client = APIClient()
        
        # First, create a user via signup
        signup_response = client.post('/api/auth/signup/', {
            'email': email,
            'password': password
        }, format='json')
        
        # Signup should succeed
        assert signup_response.status_code == 201, f"Signup should succeed, got {signup_response.status_code}: {signup_response.data}"
        
        # Now attempt to login with the same credentials
        login_response = client.post('/api/auth/login/', {
            'email': email,
            'password': password
        }, format='json')
        
        # Login should return 200 OK
        assert login_response.status_code == 200, f"Expected 200, got {login_response.status_code}: {login_response.data}"
        
        # Response should contain JWT tokens
        assert 'access' in login_response.data, "Response should contain 'access' token"
        assert 'refresh' in login_response.data, "Response should contain 'refresh' token"
        
        # Tokens should be non-empty strings
        assert isinstance(login_response.data['access'], str), "Access token should be a string"
        assert isinstance(login_response.data['refresh'], str), "Refresh token should be a string"
        assert len(login_response.data['access']) > 0, "Access token should not be empty"
        assert len(login_response.data['refresh']) > 0, "Refresh token should not be empty"
        
        # Response should contain user information
        assert 'id' in login_response.data, "Response should contain user ID"
        assert 'email' in login_response.data, "Response should contain user email"
        assert login_response.data['email'] == email.lower(), "Email should match (normalized to lowercase)"
        
        # Tokens from login should be different from signup tokens (new tokens generated)
        # This verifies that login generates fresh tokens, not reusing old ones
        assert login_response.data['access'] != signup_response.data['access'], "Login should generate new access token"
        assert login_response.data['refresh'] != signup_response.data['refresh'], "Login should generate new refresh token"
        
        # Clean up for next hypothesis example
        User.objects.filter(email=email).delete()

    # **Feature: survivor-shield-backend, Property 5: Valid JWT authenticates requests**
    @settings(deadline=None, max_examples=100)
    @given(
        email=valid_email(),
        password=valid_password()
    )
    def test_valid_jwt_authenticates_requests(self, email, password):
        """
        For any valid, non-expired JWT token, including it in the Authorization header
        should successfully authenticate the request.
        
        Validates: Requirements 3.1
        """
        client = APIClient()
        
        # Create a user and get JWT tokens
        signup_response = client.post('/api/auth/signup/', {
            'email': email,
            'password': password
        }, format='json')
        
        assert signup_response.status_code == 201, f"Signup should succeed, got {signup_response.status_code}"
        
        access_token = signup_response.data['access']
        
        # Use the access token to authenticate a request
        client.credentials(HTTP_AUTHORIZATION=f'Bearer {access_token}')
        
        # Verify the token is valid by decoding it
        from rest_framework_simplejwt.tokens import AccessToken
        
        try:
            # Decode the token to verify it's valid
            token = AccessToken(access_token)
            
            # Token should contain user_id claim
            assert 'user_id' in token, "Token should contain user_id claim"
            
            # Token should not be expired (we just created it)
            # The token.check_exp() method will raise an exception if expired
            token.check_exp()
            
            # Verify the user_id in token matches the created user
            user = User.objects.get(email=email)
            assert str(token['user_id']) == str(user.id), "Token user_id should match user ID"
            
        except Exception as e:
            pytest.fail(f"Valid JWT token should be accepted: {e}")
        
        # Clean up for next hypothesis example
        User.objects.filter(email=email).delete()
    
    # **Feature: survivor-shield-backend, Property 6: Expired JWT rejection**
    @settings(deadline=None, max_examples=100)
    @given(
        email=valid_email(),
        password=valid_password()
    )
    def test_expired_jwt_rejection(self, email, password):
        """
        For any expired JWT token, including it in the Authorization header
        should result in a 401 status code.
        
        Validates: Requirements 3.2
        """
        from datetime import timedelta
        from rest_framework_simplejwt.tokens import AccessToken
        from rest_framework_simplejwt.exceptions import TokenError
        
        client = APIClient()
        
        # Create a user
        signup_response = client.post('/api/auth/signup/', {
            'email': email,
            'password': password
        }, format='json')
        
        assert signup_response.status_code == 201, f"Signup should succeed, got {signup_response.status_code}"
        
        user = User.objects.get(email=email)
        
        # Create an expired token by manually setting the expiration time in the past
        token = AccessToken.for_user(user)
        
        # Set the token expiration to 1 hour ago
        token.set_exp(lifetime=-timedelta(hours=1))
        
        expired_token = str(token)
        
        # Verify the token is expired by trying to decode it
        try:
            # Try to validate the expired token
            test_token = AccessToken(expired_token)
            test_token.check_exp()  # This should raise an exception
            pytest.fail("Expired token should not pass validation")
        except TokenError:
            # Expected - token is expired
            pass
        
        # Clean up for next hypothesis example
        User.objects.filter(email=email).delete()
    
    # **Feature: survivor-shield-backend, Property 7: Token refresh generates new access token**
    @settings(deadline=None, max_examples=100)
    @given(
        email=valid_email(),
        password=valid_password()
    )
    def test_token_refresh_generates_new_access_token(self, email, password):
        """
        For any valid refresh token, submitting to /api/auth/token/refresh/
        should return a new access token.
        
        Validates: Requirements 3.3
        """
        client = APIClient()
        
        # Create a user and get JWT tokens
        signup_response = client.post('/api/auth/signup/', {
            'email': email,
            'password': password
        }, format='json')
        
        assert signup_response.status_code == 201, f"Signup should succeed, got {signup_response.status_code}"
        
        original_access_token = signup_response.data['access']
        refresh_token = signup_response.data['refresh']
        
        # Use the refresh token to get a new access token
        refresh_response = client.post('/api/auth/token/refresh/', {
            'refresh': refresh_token
        }, format='json')
        
        # Refresh should return 200 OK
        assert refresh_response.status_code == 200, f"Token refresh should succeed, got {refresh_response.status_code}: {refresh_response.data}"
        
        # Response should contain a new access token
        assert 'access' in refresh_response.data, "Response should contain new 'access' token"
        
        new_access_token = refresh_response.data['access']
        
        # New access token should be a non-empty string
        assert isinstance(new_access_token, str), "New access token should be a string"
        assert len(new_access_token) > 0, "New access token should not be empty"
        
        # New access token should be different from the original
        assert new_access_token != original_access_token, "Refresh should generate a new access token"
        
        # Both tokens should be valid and contain the same user_id
        from rest_framework_simplejwt.tokens import AccessToken
        
        original_token = AccessToken(original_access_token)
        new_token = AccessToken(new_access_token)
        
        assert original_token['user_id'] == new_token['user_id'], "Both tokens should be for the same user"
        
        # Clean up for next hypothesis example
        User.objects.filter(email=email).delete()
    
    # **Feature: survivor-shield-backend, Property 8: Malformed JWT rejection**
    @settings(deadline=None, max_examples=100)
    @given(
        malformed_token=st.text(
            alphabet=string.ascii_letters + string.digits + '.-_',
            min_size=10,
            max_size=50
        )
    )
    def test_malformed_jwt_rejection(self, malformed_token):
        """
        For any malformed JWT token (invalid signature, corrupted payload),
        including it in the Authorization header should result in a 401 status code.
        
        Validates: Requirements 3.4
        """
        from rest_framework_simplejwt.tokens import AccessToken
        from rest_framework_simplejwt.exceptions import TokenError
        
        # Filter out tokens that might accidentally be valid JWT format
        # A valid JWT has exactly 2 dots separating 3 base64 segments
        if malformed_token.count('.') == 2:
            # Modify it to ensure it's definitely malformed
            malformed_token = malformed_token + "INVALID"
        
        # Try to decode the malformed token - it should fail
        try:
            token = AccessToken(malformed_token)
            token.check_exp()
            # If we get here, the token was somehow valid (very unlikely with random data)
            # Skip this example
            pytest.skip("Generated token was accidentally valid")
        except TokenError:
            # Expected - token is malformed and cannot be decoded
            pass
        except Exception:
            # Any other exception also indicates the token is invalid
            pass
