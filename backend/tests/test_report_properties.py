"""
Property-based tests for Report creation.

These tests verify universal properties that should hold across all valid inputs
using Hypothesis for property-based testing.
"""
import pytest
from hypothesis import given, strategies as st, settings, HealthCheck
from rest_framework.test import APIClient
from authentication.models import User
from reports.models import Report
import string


# Custom strategies for generating test data
@st.composite
def valid_title(draw):
    """Generate valid report titles."""
    return draw(st.text(
        alphabet=string.ascii_letters + string.digits + ' .,!?-',
        min_size=1,
        max_size=200
    ).filter(lambda x: x.strip()))  # Ensure not just whitespace


@st.composite
def valid_description(draw):
    """Generate valid report descriptions."""
    return draw(st.text(
        alphabet=string.ascii_letters + string.digits + ' .,!?\n-',
        min_size=1,
        max_size=500
    ).filter(lambda x: x.strip()))  # Ensure not just whitespace


@st.composite
def optional_location(draw):
    """Generate optional location strings."""
    return draw(st.one_of(
        st.none(),
        st.text(
            alphabet=string.ascii_letters + string.digits + ' .,',
            min_size=1,
            max_size=100
        )
    ))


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


@pytest.mark.django_db(transaction=True)
@pytest.mark.property
class TestReportCreationProperties:
    """Property-based tests for Report creation."""
    
    # **Feature: survivor-shield-backend, Property 9: Anonymous reports have null user field**
    @settings(deadline=None, max_examples=100)
    @given(
        title=valid_title(),
        description=valid_description(),
        location=optional_location()
    )
    def test_anonymous_reports_have_null_user_field(self, title, description, location):
        """
        For any report submitted without authentication, the created Report record
        should have the user field set to null.
        
        Validates: Requirements 4.1
        """
        client = APIClient()
        
        # Submit report without authentication
        data = {
            'title': title,
            'description': description
        }
        
        if location is not None:
            data['location'] = location
        
        response = client.post('/api/reports/', data, format='json')
        
        # Should return 201 Created
        assert response.status_code == 201, f"Expected 201, got {response.status_code}: {response.data}"
        
        # Response should have null user field
        assert response.data['user'] is None, "Anonymous report should have null user field"
        
        # Verify in database
        report_id = response.data['id']
        report = Report.objects.get(id=report_id)
        assert report.user is None, "Report in database should have null user field"
        
        # Clean up for next hypothesis example
        report.delete()
    
    # **Feature: survivor-shield-backend, Property 10: Report requires title and description**
    @settings(deadline=None, max_examples=100)
    @given(
        has_title=st.booleans(),
        has_description=st.booleans(),
        title=valid_title(),
        description=valid_description()
    )
    def test_report_requires_title_and_description(self, has_title, has_description, title, description):
        """
        For any report submission missing either title or description field,
        the request should be rejected with validation errors.
        
        Validates: Requirements 4.2
        """
        # Skip the case where both are present (that should succeed)
        if has_title and has_description:
            return
        
        client = APIClient()
        
        # Build request data with missing fields
        data = {}
        if has_title:
            data['title'] = title
        if has_description:
            data['description'] = description
        
        response = client.post('/api/reports/', data, format='json')
        
        # Should return 400 Bad Request
        assert response.status_code == 400, f"Missing required field should return 400, got {response.status_code}: {response.data}"
        
        # Response should contain validation error for the missing field
        if not has_title:
            assert 'title' in response.data, "Response should indicate title is required"
        if not has_description:
            assert 'description' in response.data, "Response should indicate description is required"
    
    # **Feature: survivor-shield-backend, Property 11: Location field is optional**
    @settings(deadline=None, max_examples=100)
    @given(
        title=valid_title(),
        description=valid_description(),
        include_location=st.booleans(),
        location=st.text(
            alphabet=string.ascii_letters + string.digits + ' .,',
            min_size=1,
            max_size=100
        ).filter(lambda x: x.strip())  # Exclude whitespace-only strings
    )
    def test_location_field_is_optional(self, title, description, include_location, location):
        """
        For any report submission, the location field can be included or omitted,
        and both should be accepted.
        
        Validates: Requirements 4.3
        """
        client = APIClient()
        
        # Build request data
        data = {
            'title': title,
            'description': description
        }
        
        if include_location:
            data['location'] = location
        
        response = client.post('/api/reports/', data, format='json')
        
        # Should return 201 Created regardless of location presence
        assert response.status_code == 201, f"Expected 201, got {response.status_code}: {response.data}"
        
        # Verify location field in response
        if include_location:
            # Allow for potential whitespace trimming by Django/DRF
            expected_location = location.strip() if location else location
            assert response.data['location'] == expected_location, f"Location should be stored when provided. Expected: '{expected_location}', Got: '{response.data['location']}'"
        else:
            assert response.data['location'] is None or response.data['location'] == '', "Location should be null/empty when not provided"
        
        # Verify in database
        report_id = response.data['id']
        report = Report.objects.get(id=report_id)
        
        if include_location:
            # Allow for potential whitespace trimming by Django/DRF
            expected_location = location.strip() if location else location
            assert report.location == expected_location, f"Location should be stored in database when provided. Expected: '{expected_location}', Got: '{report.location}'"
        else:
            assert report.location is None or report.location == '', "Location should be null/empty in database when not provided"
        
        # Clean up for next hypothesis example
        report.delete()
    
    # **Feature: survivor-shield-backend, Property 14: Report creation generates timestamp and ID**
    @settings(deadline=None, max_examples=100)
    @given(
        title=valid_title(),
        description=valid_description(),
        location=optional_location()
    )
    def test_report_creation_generates_timestamp_and_id(self, title, description, location):
        """
        For any successfully created report, the record should have a unique identifier
        and a created_at timestamp.
        
        Validates: Requirements 4.6
        """
        client = APIClient()
        
        # Submit report
        data = {
            'title': title,
            'description': description
        }
        
        if location is not None:
            data['location'] = location
        
        response = client.post('/api/reports/', data, format='json')
        
        # Should return 201 Created
        assert response.status_code == 201, f"Expected 201, got {response.status_code}: {response.data}"
        
        # Response should contain ID
        assert 'id' in response.data, "Response should contain report ID"
        assert response.data['id'] is not None, "Report ID should not be null"
        
        # ID should be a valid UUID string
        import uuid
        try:
            uuid.UUID(str(response.data['id']))
        except (ValueError, AttributeError):
            pytest.fail(f"Report ID should be a valid UUID, got: {response.data['id']}")
        
        # Response should contain timestamp
        assert 'timestamp' in response.data, "Response should contain timestamp"
        assert response.data['timestamp'] is not None, "Timestamp should not be null"
        
        # Response should contain created_at
        assert 'created_at' in response.data, "Response should contain created_at"
        assert response.data['created_at'] is not None, "created_at should not be null"
        
        # Verify in database
        report_id = response.data['id']
        report = Report.objects.get(id=report_id)
        
        # Database record should have ID
        assert report.id is not None, "Report in database should have ID"
        assert str(report.id) == str(response.data['id']), "Database ID should match response ID"
        
        # Database record should have timestamp
        assert report.timestamp is not None, "Report in database should have timestamp"
        
        # Database record should have created_at
        assert report.created_at is not None, "Report in database should have created_at"
        
        # Timestamp and created_at should be datetime objects
        from datetime import datetime
        assert isinstance(report.timestamp, datetime), "timestamp should be a datetime object"
        assert isinstance(report.created_at, datetime), "created_at should be a datetime object"
        
        # Clean up for next hypothesis example
        report.delete()
    
    # Additional test: Verify authenticated reports associate with user
    @settings(deadline=None, max_examples=100)
    @given(
        email=valid_email(),
        password=valid_password(),
        title=valid_title(),
        description=valid_description()
    )
    def test_authenticated_reports_associate_with_user(self, email, password, title, description):
        """
        For any report submitted by an authenticated user, the created Report record
        should have the user field set to that user.
        
        This complements Property 9 by testing the authenticated case.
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
        
        # Submit report with authentication
        response = client.post('/api/reports/', {
            'title': title,
            'description': description
        }, format='json')
        
        # Should return 201 Created
        assert response.status_code == 201, f"Expected 201, got {response.status_code}: {response.data}"
        
        # Response should have user field set to the authenticated user's email
        assert response.data['user'] is not None, "Authenticated report should have user field"
        assert response.data['user'] == email.lower(), f"User field should be {email.lower()}, got {response.data['user']}"
        
        # Verify in database
        report_id = response.data['id']
        report = Report.objects.get(id=report_id)
        user = User.objects.get(email=email)
        
        assert report.user is not None, "Report in database should have user"
        assert report.user.id == user.id, "Report should be associated with the authenticated user"
        
        # Clean up for next hypothesis example
        report.delete()
        user.delete()
    
    # **Feature: survivor-shield-backend, Property 16: Non-admin report access denied**
    @settings(deadline=None, max_examples=100)
    @given(
        non_admin_email=valid_email(),
        non_admin_password=valid_password(),
        admin_email=valid_email(),
        admin_password=valid_password(),
        title=valid_title(),
        description=valid_description()
    )
    def test_non_admin_report_access_denied(self, non_admin_email, non_admin_password, 
                                           admin_email, admin_password, title, description):
        """
        For any non-admin user attempting to access GET /api/reports/{id}/,
        the request should be rejected with a 403 status code.
        
        Validates: Requirements 5.5
        """
        # Ensure emails are different
        if non_admin_email.lower() == admin_email.lower():
            return
        
        # Clean up any existing users with these emails first (for Hypothesis replay)
        User.objects.filter(email__in=[non_admin_email, admin_email]).delete()
        
        client = APIClient()
        
        # Create an admin user
        admin_user = User.objects.create_user(
            email=admin_email,
            password=admin_password
        )
        admin_user.is_admin = True
        admin_user.save()
        
        # Admin creates a report
        admin_client = APIClient()
        admin_login = admin_client.post('/api/auth/login/', {
            'email': admin_email,
            'password': admin_password
        }, format='json')
        
        assert admin_login.status_code == 200, f"Admin login should succeed, got {admin_login.status_code}"
        
        admin_token = admin_login.data['access']
        admin_client.credentials(HTTP_AUTHORIZATION=f'Bearer {admin_token}')
        
        # Create a report as admin
        report_response = admin_client.post('/api/reports/', {
            'title': title,
            'description': description
        }, format='json')
        
        assert report_response.status_code == 201, f"Report creation should succeed, got {report_response.status_code}"
        report_id = report_response.data['id']
        
        # Create a non-admin user
        non_admin_signup = client.post('/api/auth/signup/', {
            'email': non_admin_email,
            'password': non_admin_password
        }, format='json')
        
        assert non_admin_signup.status_code == 201, f"Non-admin signup should succeed, got {non_admin_signup.status_code}"
        
        non_admin_token = non_admin_signup.data['access']
        client.credentials(HTTP_AUTHORIZATION=f'Bearer {non_admin_token}')
        
        # Verify non-admin user is not an admin
        non_admin_user = User.objects.get(email=non_admin_email)
        assert not non_admin_user.is_admin, "User should not be an admin"
        
        # Test 1: Non-admin tries to retrieve specific report
        retrieve_response = client.get(f'/api/reports/{report_id}/')
        assert retrieve_response.status_code == 403, \
            f"Non-admin should get 403 when retrieving report, got {retrieve_response.status_code}"
        
        # Test 2: Non-admin tries to list all reports
        list_response = client.get('/api/reports/')
        assert list_response.status_code == 403, \
            f"Non-admin should get 403 when listing reports, got {list_response.status_code}"
        
        # Test 3: Verify admin CAN access the report (positive control)
        admin_retrieve = admin_client.get(f'/api/reports/{report_id}/')
        assert admin_retrieve.status_code == 200, \
            f"Admin should be able to retrieve report, got {admin_retrieve.status_code}"
        
        # Test 4: Verify unauthenticated user cannot access (401 is acceptable for unauthenticated)
        anon_client = APIClient()
        anon_retrieve = anon_client.get(f'/api/reports/{report_id}/')
        # Unauthenticated users may get 401 (Unauthorized) or 403 (Forbidden) depending on DRF settings
        assert anon_retrieve.status_code in [401, 403], \
            f"Anonymous user should get 401 or 403 when retrieving report, got {anon_retrieve.status_code}"
        
        # Clean up for next hypothesis example
        Report.objects.filter(id=report_id).delete()
        User.objects.filter(email__in=[non_admin_email, admin_email]).delete()
    
    # **Feature: survivor-shield-backend, Property 15: Admin review updates reviewed_by field**
    @settings(deadline=None, max_examples=100, suppress_health_check=[HealthCheck.too_slow])
    @given(
        admin_email=valid_email(),
        admin_password=valid_password(),
        title=valid_title(),
        description=valid_description()
    )
    def test_admin_review_updates_reviewed_by_field(self, admin_email, admin_password, title, description):
        """
        For any report marked as reviewed by an admin, the reviewed_by field should be
        updated with that admin's identifier.
        
        Validates: Requirements 5.4
        """
        # Clean up any existing users with this email first (for Hypothesis replay)
        User.objects.filter(email=admin_email).delete()
        
        # Create an admin user
        admin_user = User.objects.create_user(
            email=admin_email,
            password=admin_password,
            is_staff=True,
            is_superuser=True
        )
        admin_user.is_admin = True
        admin_user.save()
        
        # Create a report (initially not reviewed)
        report = Report.objects.create(
            title=title,
            description=description
        )
        
        # Verify report is initially not reviewed
        assert report.reviewed_by is None, "Report should initially have null reviewed_by field"
        
        # Simulate admin marking the report as reviewed using the admin action
        from django.test import RequestFactory
        from reports.admin import mark_as_reviewed, ReportAdmin
        from django.contrib.admin.sites import AdminSite
        
        factory = RequestFactory()
        request = factory.post('/')
        request.user = admin_user
        
        # Create admin instance
        admin_site = AdminSite()
        report_admin = ReportAdmin(Report, admin_site)
        
        # Mock the message_user method to avoid errors
        from unittest.mock import Mock
        report_admin.message_user = Mock()
        
        # Get queryset with the report
        queryset = Report.objects.filter(id=report.id)
        
        # Mark as reviewed using the admin action
        mark_as_reviewed(report_admin, request, queryset)
        
        # Refresh from database
        report.refresh_from_db()
        
        # Verify reviewed_by field is updated with admin's identifier
        assert report.reviewed_by is not None, "Report should have reviewed_by field set after admin review"
        assert report.reviewed_by.id == admin_user.id, \
            f"Report reviewed_by should be admin user {admin_user.id}, got {report.reviewed_by.id if report.reviewed_by else None}"
        assert report.reviewed_by.email == admin_email, \
            f"Report reviewed_by email should be {admin_email}, got {report.reviewed_by.email if report.reviewed_by else None}"
        
        # Clean up for next hypothesis example
        report.delete()
        admin_user.delete()
