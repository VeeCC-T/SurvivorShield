"""
Tests for Resource Django Admin functionality.

Validates: Requirements 5.1
"""
import pytest
from django.contrib.admin.sites import AdminSite
from django.contrib.auth import get_user_model
from django.test import RequestFactory
from django.http import HttpResponse
from resources.admin import ResourceAdmin, export_resources_csv, duplicate_resources
from resources.models import Resource

User = get_user_model()


@pytest.fixture
def admin_user(db):
    """Create an admin user for testing."""
    return User.objects.create_user(
        email='admin@example.com',
        password='adminpass123',
        is_staff=True,
        is_superuser=True,
        is_admin=True
    )


@pytest.fixture
def resource_admin():
    """Create a ResourceAdmin instance."""
    site = AdminSite()
    return ResourceAdmin(Resource, site)


@pytest.fixture
def sample_resources(db):
    """Create sample resources for testing."""
    resources = [
        Resource.objects.create(
            name='Crisis Center',
            category='counseling',
            address='123 Main St',
            lat=40.7128,
            lng=-74.0060,
            phone='555-0001',
            website='https://crisis.example.com',
            languages=['English', 'Spanish']
        ),
        Resource.objects.create(
            name='Legal Aid',
            category='legal',
            address='456 Oak Ave',
            lat=40.7589,
            lng=-73.9851,
            phone='555-0002',
            website='https://legal.example.com',
            languages=['English', 'French']
        ),
        Resource.objects.create(
            name='Safe House',
            category='shelter',
            address='789 Pine Rd',
            phone='555-0003',
            languages=['English']
        ),
    ]
    return resources


@pytest.mark.django_db
class TestResourceAdmin:
    """Test ResourceAdmin configuration and functionality."""
    
    def test_list_display_fields(self, resource_admin):
        """Test that list_display contains expected fields."""
        expected_fields = [
            'name', 
            'category', 
            'phone', 
            'location_display',
            'languages_display',
            'created_at'
        ]
        assert resource_admin.list_display == expected_fields
    
    def test_list_filter_fields(self, resource_admin):
        """Test that list_filter contains expected fields."""
        assert 'category' in resource_admin.list_filter
        assert len(resource_admin.list_filter) >= 1
    
    def test_search_fields(self, resource_admin):
        """Test that search_fields contains expected fields."""
        expected_fields = ['name', 'category', 'address', 'phone']
        assert resource_admin.search_fields == expected_fields
    
    def test_readonly_fields(self, resource_admin):
        """Test that readonly_fields contains id and created_at."""
        assert 'id' in resource_admin.readonly_fields
        assert 'created_at' in resource_admin.readonly_fields
    
    def test_actions_configured(self, resource_admin):
        """Test that bulk actions are configured."""
        action_names = [action.__name__ for action in resource_admin.actions]
        assert 'export_resources_csv' in action_names
        assert 'duplicate_resources' in action_names
    
    def test_location_display_with_coordinates(self, resource_admin, sample_resources):
        """Test location_display method with coordinates."""
        resource = sample_resources[0]  # Has lat/lng
        display = resource_admin.location_display(resource)
        assert '40.7128' in display
        assert '-74.006' in display  # Decimal precision may vary
    
    def test_location_display_without_coordinates(self, resource_admin, sample_resources):
        """Test location_display method without coordinates."""
        resource = sample_resources[2]  # No lat/lng
        display = resource_admin.location_display(resource)
        assert display == "No coordinates"
    
    def test_languages_display_with_languages(self, resource_admin, sample_resources):
        """Test languages_display method with languages."""
        resource = sample_resources[0]
        display = resource_admin.languages_display(resource)
        assert 'English' in display
        assert 'Spanish' in display
    
    def test_languages_display_without_languages(self, resource_admin):
        """Test languages_display method without languages."""
        resource = Resource.objects.create(
            name='Test Resource',
            category='test',
            address='Test Address',
            phone='555-0000',
            languages=[]
        )
        display = resource_admin.languages_display(resource)
        assert display == "Not specified"


@pytest.mark.django_db
class TestResourceAdminActions:
    """Test ResourceAdmin bulk actions."""
    
    def test_export_resources_csv(self, admin_user, sample_resources):
        """Test CSV export action."""
        factory = RequestFactory()
        request = factory.get('/admin/resources/resource/')
        request.user = admin_user
        
        site = AdminSite()
        admin = ResourceAdmin(Resource, site)
        
        queryset = Resource.objects.all()
        response = export_resources_csv(admin, request, queryset)
        
        # Verify response is CSV
        assert isinstance(response, HttpResponse)
        assert response['Content-Type'] == 'text/csv'
        assert 'attachment' in response['Content-Disposition']
        assert 'resources_' in response['Content-Disposition']
        
        # Verify CSV content
        content = response.content.decode('utf-8')
        assert 'ID' in content
        assert 'Name' in content
        assert 'Category' in content
        assert 'Crisis Center' in content
        assert 'Legal Aid' in content
        assert 'Safe House' in content
    
    def test_duplicate_resources_action(self, admin_user, sample_resources):
        """Test duplicate resources action."""
        factory = RequestFactory()
        request = factory.get('/admin/resources/resource/')
        request.user = admin_user
        
        # Mock message_user method
        messages = []
        def mock_message_user(request, message):
            messages.append(message)
        
        site = AdminSite()
        admin = ResourceAdmin(Resource, site)
        admin.message_user = mock_message_user
        
        initial_count = Resource.objects.count()
        queryset = Resource.objects.filter(name='Crisis Center')
        
        duplicate_resources(admin, request, queryset)
        
        # Verify resource was duplicated
        assert Resource.objects.count() == initial_count + 1
        
        # Verify duplicated resource has "(Copy)" suffix
        duplicated = Resource.objects.filter(name__contains='(Copy)').first()
        assert duplicated is not None
        assert 'Crisis Center (Copy)' == duplicated.name
        
        # Verify message was sent
        assert len(messages) == 1
        assert '1 resource(s) duplicated successfully' in messages[0]
    
    def test_duplicate_multiple_resources(self, admin_user, sample_resources):
        """Test duplicating multiple resources at once."""
        factory = RequestFactory()
        request = factory.get('/admin/resources/resource/')
        request.user = admin_user
        
        messages = []
        def mock_message_user(request, message):
            messages.append(message)
        
        site = AdminSite()
        admin = ResourceAdmin(Resource, site)
        admin.message_user = mock_message_user
        
        initial_count = Resource.objects.count()
        queryset = Resource.objects.filter(category__in=['counseling', 'legal'])
        
        duplicate_resources(admin, request, queryset)
        
        # Verify resources were duplicated
        assert Resource.objects.count() == initial_count + 2
        
        # Verify message indicates 2 resources
        assert '2 resource(s) duplicated successfully' in messages[0]


@pytest.mark.django_db
class TestResourceAdminFieldsets:
    """Test ResourceAdmin fieldsets configuration."""
    
    def test_fieldsets_structure(self, resource_admin):
        """Test that fieldsets are properly configured."""
        assert resource_admin.fieldsets is not None
        assert len(resource_admin.fieldsets) == 4
        
        # Check fieldset names
        fieldset_names = [fs[0] for fs in resource_admin.fieldsets]
        assert 'Basic Information' in fieldset_names
        assert 'Location' in fieldset_names
        assert 'Additional Information' in fieldset_names
        assert 'Metadata' in fieldset_names
    
    def test_basic_information_fieldset(self, resource_admin):
        """Test Basic Information fieldset contains correct fields."""
        basic_info = resource_admin.fieldsets[0]
        fields = basic_info[1]['fields']
        assert 'id' in fields
        assert 'name' in fields
        assert 'category' in fields
        assert 'phone' in fields
        assert 'website' in fields
    
    def test_location_fieldset(self, resource_admin):
        """Test Location fieldset contains correct fields."""
        location = resource_admin.fieldsets[1]
        fields = location[1]['fields']
        assert 'address' in fields
        assert 'lat' in fields
        assert 'lng' in fields
    
    def test_metadata_fieldset_collapsed(self, resource_admin):
        """Test Metadata fieldset is collapsed by default."""
        metadata = resource_admin.fieldsets[3]
        assert 'collapse' in metadata[1]['classes']
