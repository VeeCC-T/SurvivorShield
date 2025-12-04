"""
Integration tests for Report workflow.
"""
import pytest
from django.contrib.auth import get_user_model
from django.core.files.uploadedfile import SimpleUploadedFile
from rest_framework.test import APIClient
from reports.models import Report

User = get_user_model()


@pytest.mark.django_db
class TestReportWorkflow:
    """Test complete Report workflow scenarios."""
    
    def test_anonymous_report_submission_workflow(self):
        """Test complete workflow for anonymous report submission."""
        client = APIClient()
        
        # Submit anonymous report
        response = client.post('/api/reports/', {
            'title': 'Anonymous Incident',
            'description': 'This is a test incident report',
            'location': 'Test Location',
            'tags': ['urgent', 'test']
        }, format='json')
        
        assert response.status_code == 201
        assert response.data['title'] == 'Anonymous Incident'
        assert response.data['user'] is None
        assert response.data['location'] == 'Test Location'
        assert response.data['tags'] == ['urgent', 'test']
        
        # Verify report was created in database
        report = Report.objects.get(id=response.data['id'])
        assert report.user is None
        assert report.title == 'Anonymous Incident'
    
    def test_authenticated_report_submission_workflow(self):
        """Test complete workflow for authenticated report submission."""
        # Create user
        user = User.objects.create_user(
            email="reporter@example.com",
            password="testpass123"
        )
        
        client = APIClient()
        client.force_authenticate(user=user)
        
        # Submit authenticated report
        response = client.post('/api/reports/', {
            'title': 'Authenticated Incident',
            'description': 'This is a test incident report from authenticated user'
        }, format='json')
        
        assert response.status_code == 201
        assert response.data['user'] == user.email
        
        # Verify report was created with user association
        report = Report.objects.get(id=response.data['id'])
        assert report.user == user
    
    def test_admin_review_workflow(self):
        """Test admin reviewing reports workflow."""
        # Create regular user and admin
        user = User.objects.create_user(
            email="reporter@example.com",
            password="testpass123"
        )
        admin = User.objects.create_user(
            email="admin@example.com",
            password="adminpass123",
            is_admin=True
        )
        
        # Create a report
        report = Report.objects.create(
            title="Test Report",
            description="Test Description",
            user=user
        )
        
        # Admin lists reports
        client = APIClient()
        client.force_authenticate(user=admin)
        
        response = client.get('/api/reports/')
        assert response.status_code == 200
        assert len(response.data['results']) == 1
        
        # Admin retrieves specific report
        response = client.get(f'/api/reports/{report.id}/')
        assert response.status_code == 200
        assert response.data['title'] == "Test Report"
        
        # Admin marks report as reviewed (via Django admin or direct update)
        report.reviewed_by = admin
        report.save()
        
        # Verify review status
        response = client.get(f'/api/reports/{report.id}/')
        assert response.status_code == 200
        assert response.data['reviewed_by'] == admin.email
    
    def test_file_upload_workflow(self):
        """Test report submission with file attachments."""
        client = APIClient()
        
        # Create test files
        file1 = SimpleUploadedFile(
            "test1.pdf",
            b"PDF content here",
            content_type="application/pdf"
        )
        file2 = SimpleUploadedFile(
            "test2.jpg",
            b"Image content here",
            content_type="image/jpeg"
        )
        
        # Submit report with files
        response = client.post('/api/reports/', {
            'title': 'Report with Attachments',
            'description': 'This report has file attachments',
            'files': [file1, file2]
        }, format='multipart')
        
        assert response.status_code == 201
        assert len(response.data['attachments']) == 2
        
        # Verify files are stored with proper paths
        for path in response.data['attachments']:
            assert path.startswith('reports/')
            assert '/' in path  # Should have year/month structure
    
    def test_permission_enforcement_workflow(self):
        """Test that permissions are properly enforced."""
        # Create regular user and admin
        regular_user = User.objects.create_user(
            email="user@example.com",
            password="userpass123"
        )
        admin = User.objects.create_user(
            email="admin@example.com",
            password="adminpass123",
            is_admin=True
        )
        
        # Create a report
        report = Report.objects.create(
            title="Test Report",
            description="Test Description"
        )
        
        # Regular user cannot list reports
        client = APIClient()
        client.force_authenticate(user=regular_user)
        response = client.get('/api/reports/')
        assert response.status_code == 403
        
        # Regular user cannot retrieve specific report
        response = client.get(f'/api/reports/{report.id}/')
        assert response.status_code == 403
        
        # Admin can list reports
        client.force_authenticate(user=admin)
        response = client.get('/api/reports/')
        assert response.status_code == 200
        
        # Admin can retrieve specific report
        response = client.get(f'/api/reports/{report.id}/')
        assert response.status_code == 200
    
    def test_validation_workflow(self):
        """Test validation errors are properly returned."""
        client = APIClient()
        
        # Missing title
        response = client.post('/api/reports/', {
            'description': 'Test description'
        }, format='json')
        assert response.status_code == 400
        assert 'title' in response.data
        
        # Missing description
        response = client.post('/api/reports/', {
            'title': 'Test title'
        }, format='json')
        assert response.status_code == 400
        assert 'description' in response.data
        
        # Empty title
        response = client.post('/api/reports/', {
            'title': '   ',
            'description': 'Test description'
        }, format='json')
        assert response.status_code == 400
        
        # Empty description
        response = client.post('/api/reports/', {
            'title': 'Test title',
            'description': '   '
        }, format='json')
        assert response.status_code == 400
