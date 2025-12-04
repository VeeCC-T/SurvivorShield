"""
Test that all models are properly registered in Django admin.
"""
import pytest
from django.contrib import admin
from resources.models import Resource
from reports.models import Report


@pytest.mark.django_db
class TestAdminRegistration:
    """Test that models are registered in Django admin."""
    
    def test_resource_registered_in_admin(self):
        """Test that Resource model is registered in admin."""
        assert Resource in admin.site._registry
        
    def test_report_registered_in_admin(self):
        """Test that Report model is registered in admin."""
        assert Report in admin.site._registry
