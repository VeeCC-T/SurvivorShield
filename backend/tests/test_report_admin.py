"""
Tests for Report admin functionality.
"""
import pytest
from django.contrib.admin.sites import AdminSite
from django.contrib.auth import get_user_model
from django.test import RequestFactory
from reports.admin import ReportAdmin, mark_as_reviewed, export_reports_csv
from reports.models import Report

User = get_user_model()


@pytest.mark.django_db
class TestReportAdmin:
    """Test Report admin functionality."""
    
    def setup_method(self):
        """Set up test data."""
        self.factory = RequestFactory()
        self.site = AdminSite()
        self.admin = ReportAdmin(Report, self.site)
        
        # Create test users
        self.admin_user = User.objects.create_user(
            email='admin@example.com',
            password='testpass123',
            is_staff=True,
            is_superuser=True
        )
        self.regular_user = User.objects.create_user(
            email='user@example.com',
            password='testpass123'
        )
        
        # Create test reports
        self.report1 = Report.objects.create(
            title='Test Report 1',
            description='Test description 1',
            user=self.regular_user
        )
        self.report2 = Report.objects.create(
            title='Test Report 2',
            description='Test description 2'
        )
    
    def test_list_display_fields(self):
        """Test that list display includes required fields."""
        expected_fields = ['title', 'timestamp', 'reviewed_by', 'user_display', 'location', 'attachments_count']
        assert self.admin.list_display == expected_fields
    
    def test_list_filters(self):
        """Test that list filters include date and reviewed status."""
        assert 'timestamp' in self.admin.list_filter
        assert 'reviewed_by' in self.admin.list_filter
    
    def test_readonly_fields(self):
        """Test that sensitive fields are read-only."""
        readonly_fields = self.admin.get_readonly_fields(None, self.report1)
        assert 'id' in readonly_fields
        assert 'timestamp' in readonly_fields
        assert 'created_at' in readonly_fields
        assert 'attachments' in readonly_fields
        assert 'user' in readonly_fields
    
    def test_user_display_method(self):
        """Test user_display method shows email or Anonymous."""
        assert self.admin.user_display(self.report1) == 'user@example.com'
        assert self.admin.user_display(self.report2) == 'Anonymous'
    
    def test_attachments_count_method(self):
        """Test attachments_count method returns correct count."""
        assert self.admin.attachments_count(self.report1) == 0
        
        # Add attachments
        self.report1.attachments = ['file1.pdf', 'file2.jpg']
        self.report1.save()
        assert self.admin.attachments_count(self.report1) == 2
    
    def test_mark_as_reviewed_action(self):
        """Test mark_as_reviewed action updates reviewed_by field."""
        from unittest.mock import Mock
        
        request = self.factory.post('/')
        request.user = self.admin_user
        
        # Mock the admin's message_user method
        self.admin.message_user = Mock()
        
        queryset = Report.objects.filter(id__in=[self.report1.id, self.report2.id])
        
        # Initially not reviewed
        assert self.report1.reviewed_by is None
        assert self.report2.reviewed_by is None
        
        # Mark as reviewed
        mark_as_reviewed(self.admin, request, queryset)
        
        # Refresh from database
        self.report1.refresh_from_db()
        self.report2.refresh_from_db()
        
        # Should be marked as reviewed by admin user
        assert self.report1.reviewed_by == self.admin_user
        assert self.report2.reviewed_by == self.admin_user
        
        # Verify message_user was called
        self.admin.message_user.assert_called_once()
    
    def test_export_csv_action(self):
        """Test CSV export action returns proper response."""
        request = self.factory.post('/')
        request.user = self.admin_user
        
        queryset = Report.objects.filter(id__in=[self.report1.id, self.report2.id])
        
        response = export_reports_csv(self.admin, request, queryset)
        
        assert response.status_code == 200
        assert response['Content-Type'] == 'text/csv'
        assert 'attachment; filename=' in response['Content-Disposition']
        
        # Check CSV content contains report data
        content = response.content.decode('utf-8')
        assert 'Test Report 1' in content
        assert 'Test Report 2' in content
        assert 'user@example.com' in content
        assert 'Anonymous' in content
    
    def test_save_model_sets_reviewed_by(self):
        """Test that save_model sets reviewed_by when admin saves report."""
        request = self.factory.post('/')
        request.user = self.admin_user
        
        # Create a mock form
        class MockForm:
            changed_data = []
        
        form = MockForm()
        
        # Initially not reviewed
        assert self.report1.reviewed_by is None
        
        # Save the model (simulating admin save)
        self.admin.save_model(request, self.report1, form, change=True)
        
        # Should be marked as reviewed by admin user
        assert self.report1.reviewed_by == self.admin_user