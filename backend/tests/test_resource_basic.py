"""
Basic tests for Resource model and endpoints.
"""
import pytest
from decimal import Decimal
from django.contrib.auth import get_user_model
from rest_framework.test import APIClient
from resources.models import Resource

User = get_user_model()


@pytest.mark.django_db
class TestResourceModel:
    """Test Resource model functionality."""
    
    def test_create_resource(self):
        """Test creating a resource."""
        resource = Resource.objects.create(
            name="Test Shelter",
            category="shelter",
            address="123 Main St",
            lat=Decimal("40.7128"),
            lng=Decimal("-74.0060"),
            phone="555-1234",
            website="https://example.com",
            languages=["English", "Spanish"]
        )
        
        assert resource.id is not None
        assert resource.name == "Test Shelter"
        assert resource.category == "shelter"
        assert resource.lat == Decimal("40.7128")
        assert resource.lng == Decimal("-74.0060")
        assert resource.languages == ["English", "Spanish"]
    
    def test_resource_without_coordinates(self):
        """Test creating a resource without coordinates."""
        resource = Resource.objects.create(
            name="Test Hotline",
            category="hotline",
            address="Virtual",
            phone="555-5678"
        )
        
        assert resource.lat is None
        assert resource.lng is None
    
    def test_resource_str_representation(self):
        """Test the string representation of Resource."""
        resource = Resource.objects.create(
            name="Test Resource",
            category="counseling",
            address="456 Oak Ave",
            phone="555-9999"
        )
        
        assert str(resource) == "Test Resource (counseling)"


@pytest.mark.django_db
class TestResourceEndpoints:
    """Test Resource API endpoints."""
    
    def test_anonymous_can_list_resources(self):
        """Test that anonymous users can list resources."""
        client = APIClient()
        
        # Create a test resource
        Resource.objects.create(
            name="Public Resource",
            category="shelter",
            address="789 Elm St",
            phone="555-1111"
        )
        
        response = client.get('/api/resources/')
        assert response.status_code == 200
        assert len(response.data['results']) == 1
    
    def test_anonymous_can_retrieve_resource(self):
        """Test that anonymous users can retrieve a specific resource."""
        client = APIClient()
        
        resource = Resource.objects.create(
            name="Public Resource",
            category="shelter",
            address="789 Elm St",
            phone="555-1111"
        )
        
        response = client.get(f'/api/resources/{resource.id}/')
        assert response.status_code == 200
        assert response.data['name'] == "Public Resource"
    
    def test_anonymous_cannot_create_resource(self):
        """Test that anonymous users cannot create resources."""
        client = APIClient()
        
        response = client.post('/api/resources/', {
            'name': 'New Resource',
            'category': 'shelter',
            'address': '123 Test St',
            'phone': '555-0000'
        })
        
        # Anonymous users get 401 (Unauthorized) because they're not authenticated
        assert response.status_code == 401
    
    def test_non_admin_cannot_create_resource(self):
        """Test that non-admin users cannot create resources."""
        client = APIClient()
        user = User.objects.create_user(
            email='user@example.com',
            password='testpass123'
        )
        client.force_authenticate(user=user)
        
        response = client.post('/api/resources/', {
            'name': 'New Resource',
            'category': 'shelter',
            'address': '123 Test St',
            'phone': '555-0000'
        })
        
        assert response.status_code == 403
    
    def test_admin_can_create_resource(self):
        """Test that admin users can create resources."""
        client = APIClient()
        admin = User.objects.create_user(
            email='admin@example.com',
            password='adminpass123',
            is_admin=True
        )
        client.force_authenticate(user=admin)
        
        response = client.post('/api/resources/', {
            'name': 'New Resource',
            'category': 'shelter',
            'address': '123 Test St',
            'phone': '555-0000',
            'website': 'https://example.com',
            'languages': ['English']
        }, format='json')
        
        if response.status_code != 201:
            print(f"Error: {response.data}")
        
        assert response.status_code == 201
        assert response.data['name'] == 'New Resource'
    
    def test_category_filtering(self):
        """Test filtering resources by category."""
        client = APIClient()
        
        Resource.objects.create(
            name="Shelter 1",
            category="shelter",
            address="123 Main St",
            phone="555-1111"
        )
        Resource.objects.create(
            name="Counseling 1",
            category="counseling",
            address="456 Oak Ave",
            phone="555-2222"
        )
        
        response = client.get('/api/resources/?category=shelter')
        assert response.status_code == 200
        assert len(response.data['results']) == 1
        assert response.data['results'][0]['category'] == 'shelter'
