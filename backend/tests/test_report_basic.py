"""
Basic tests for Report model and endpoints.
"""
import pytest
from django.contrib.auth import get_user_model
from rest_framework.test import APIClient
from reports.models import Report

User = get_user_model()


@pytest.mark.django_db
class TestReportModel:
    """Test Report model functionality."""
    
    def test_create_anonymous_report(self):
        """Test creating a report without a user."""
        report = Report.objects.create(
            title="Test Report",
            description="Test Description"
        )
        assert report.id is not None
        assert report.user is None
        assert report.title == "Test Report"
        assert report.description == "Test Description"
        assert report.timestamp is not None
    
    def test_create_authenticated_report(self):
        """Test creating a report with a user."""
        user = User.objects.create_user(
            email="test@example.com",
            password="testpass123"
        )
        report = Report.objects.create(
            title="Test Report",
            description="Test Description",
            user=user
        )
        assert report.user == user
    
    def test_report_with_location(self):
        """Test creating a report with location."""
        report = Report.objects.create(
            title="Test Report",
            description="Test Description",
            location="Test Location"
        )
        assert report.location == "Test Location"
    
    def test_report_with_tags(self):
        """Test creating a report with tags."""
        report = Report.objects.create(
            title="Test Report",
            description="Test Description",
            tags=["tag1", "tag2"]
        )
        assert report.tags == ["tag1", "tag2"]


@pytest.mark.django_db
class TestReportEndpoints:
    """Test Report API endpoints."""
    
    def test_anonymous_can_create_report(self):
        """Test that anonymous users can create reports."""
        client = APIClient()
        response = client.post('/api/reports/', {
            'title': 'Anonymous Report',
            'description': 'Test description'
        })
        assert response.status_code == 201
        assert response.data['title'] == 'Anonymous Report'
        assert response.data['user'] is None
    
    def test_authenticated_can_create_report(self):
        """Test that authenticated users can create reports."""
        user = User.objects.create_user(
            email="test@example.com",
            password="testpass123"
        )
        client = APIClient()
        client.force_authenticate(user=user)
        
        response = client.post('/api/reports/', {
            'title': 'Authenticated Report',
            'description': 'Test description'
        })
        assert response.status_code == 201
        assert response.data['user'] == user.email
    
    def test_non_admin_cannot_list_reports(self):
        """Test that non-admin users cannot list reports."""
        user = User.objects.create_user(
            email="test@example.com",
            password="testpass123"
        )
        client = APIClient()
        client.force_authenticate(user=user)
        
        response = client.get('/api/reports/')
        assert response.status_code == 403
    
    def test_admin_can_list_reports(self):
        """Test that admin users can list reports."""
        admin = User.objects.create_user(
            email="admin@example.com",
            password="adminpass123",
            is_admin=True
        )
        
        # Create a test report
        Report.objects.create(
            title="Test Report",
            description="Test Description"
        )
        
        client = APIClient()
        client.force_authenticate(user=admin)
        
        response = client.get('/api/reports/')
        assert response.status_code == 200
        assert len(response.data['results']) == 1
    
    def test_admin_can_retrieve_report(self):
        """Test that admin users can retrieve specific reports."""
        admin = User.objects.create_user(
            email="admin@example.com",
            password="adminpass123",
            is_admin=True
        )
        
        report = Report.objects.create(
            title="Test Report",
            description="Test Description"
        )
        
        client = APIClient()
        client.force_authenticate(user=admin)
        
        response = client.get(f'/api/reports/{report.id}/')
        assert response.status_code == 200
        assert response.data['title'] == "Test Report"
    
    def test_report_requires_title(self):
        """Test that title is required."""
        client = APIClient()
        response = client.post('/api/reports/', {
            'description': 'Test description'
        })
        assert response.status_code == 400
        assert 'title' in response.data
    
    def test_report_requires_description(self):
        """Test that description is required."""
        client = APIClient()
        response = client.post('/api/reports/', {
            'title': 'Test Title'
        })
        assert response.status_code == 400
        assert 'description' in response.data
