"""
Property-based tests for Resource endpoints.

These tests verify universal properties that should hold across all valid inputs
using Hypothesis for property-based testing.
"""
import pytest
import string
from hypothesis import given, strategies as st, settings
from rest_framework.test import APIClient
from resources.models import Resource
from resources.utils import haversine_distance
from decimal import Decimal


# Custom strategies for generating test data
@st.composite
def valid_latitude(draw):
    """Generate valid latitude values (-90 to 90)."""
    return draw(st.floats(min_value=-90.0, max_value=90.0, allow_nan=False, allow_infinity=False))


@st.composite
def valid_longitude(draw):
    """Generate valid longitude values (-180 to 180)."""
    return draw(st.floats(min_value=-180.0, max_value=180.0, allow_nan=False, allow_infinity=False))


@st.composite
def valid_radius(draw):
    """Generate valid radius values (1 to 1000 km)."""
    return draw(st.floats(min_value=1.0, max_value=1000.0, allow_nan=False, allow_infinity=False))


@st.composite
def resource_name(draw):
    """Generate valid resource names."""
    return draw(st.text(min_size=1, max_size=100, alphabet=st.characters(blacklist_categories=('Cs', 'Cc'))))


@st.composite
def resource_category(draw):
    """Generate valid resource categories."""
    categories = ['shelter', 'counseling', 'legal', 'medical', 'hotline', 'support_group']
    return draw(st.sampled_from(categories))


@st.composite
def phone_number(draw):
    """Generate valid phone numbers."""
    # Generate a simple phone number format
    area_code = draw(st.integers(min_value=100, max_value=999))
    prefix = draw(st.integers(min_value=100, max_value=999))
    line = draw(st.integers(min_value=1000, max_value=9999))
    return f"{area_code}-{prefix}-{line}"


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
class TestResourceProperties:
    """Property-based tests for resources."""
    
    # **Feature: survivor-shield-backend, Property 17: Geo-filtered resources ordered by distance**
    @settings(deadline=None, max_examples=100)
    @given(
        user_lat=valid_latitude(),
        user_lng=valid_longitude(),
        radius=valid_radius(),
        num_resources=st.integers(min_value=3, max_value=10)
    )
    def test_geo_filtered_resources_ordered_by_distance(self, user_lat, user_lng, radius, num_resources):
        """
        For any GET /api/resources/ request with latitude and longitude parameters,
        the returned resources should be ordered by distance from the provided location
        (nearest first).
        
        Validates: Requirements 6.1
        """
        client = APIClient()
        
        # Create multiple resources at various locations
        created_resources = []
        for i in range(num_resources):
            # Generate random coordinates within a reasonable range
            # Use a strategy that creates resources both inside and outside the radius
            resource_lat = user_lat + (i - num_resources/2) * 0.1  # Spread resources around user
            resource_lng = user_lng + (i - num_resources/2) * 0.1
            
            # Clamp to valid ranges
            resource_lat = max(-90.0, min(90.0, resource_lat))
            resource_lng = max(-180.0, min(180.0, resource_lng))
            
            resource = Resource.objects.create(
                name=f"Test Resource {i}",
                category="shelter",
                address=f"{i} Test Street",
                lat=Decimal(str(resource_lat)),
                lng=Decimal(str(resource_lng)),
                phone=f"555-{1000+i:04d}"
            )
            created_resources.append(resource)
        
        # Make request with geo-filtering
        response = client.get(
            f'/api/resources/?lat={user_lat}&lng={user_lng}&radius={radius}'
        )
        
        # Should return 200 OK
        assert response.status_code == 200, f"Expected 200, got {response.status_code}: {response.data}"
        
        # Get the returned resources
        returned_resources = response.data
        
        # If no resources returned, that's valid (all outside radius)
        if len(returned_resources) == 0:
            return
        
        # Verify all returned resources have distance field
        for resource in returned_resources:
            assert 'distance' in resource, "Each resource should have a 'distance' field"
            assert isinstance(resource['distance'], (int, float)), "Distance should be numeric"
            assert resource['distance'] >= 0, "Distance should be non-negative"
        
        # Extract distances
        distances = [r['distance'] for r in returned_resources]
        
        # Property: Distances should be in ascending order (nearest first)
        for i in range(len(distances) - 1):
            assert distances[i] <= distances[i + 1], \
                f"Resources should be ordered by distance. Found {distances[i]} > {distances[i+1]} at positions {i} and {i+1}"
        
        # Property: All returned resources should be within the specified radius
        for resource in returned_resources:
            assert resource['distance'] <= radius, \
                f"Resource at distance {resource['distance']} km exceeds radius {radius} km"
        
        # Property: Verify distances are calculated correctly using Haversine formula
        for resource in returned_resources:
            # Find the corresponding created resource
            resource_obj = Resource.objects.get(id=resource['id'])
            
            # Calculate expected distance
            expected_distance = haversine_distance(
                user_lat, user_lng,
                float(resource_obj.lat), float(resource_obj.lng)
            )
            
            # Allow small floating point differences (within 0.1 km)
            assert abs(resource['distance'] - expected_distance) < 0.1, \
                f"Distance mismatch: API returned {resource['distance']}, expected {expected_distance}"
    
    # **Feature: survivor-shield-backend, Property 18: Category filtering returns matching resources**
    @settings(deadline=None, max_examples=100)
    @given(
        category=resource_category(),
        num_resources=st.integers(min_value=3, max_value=10)
    )
    def test_category_filtering_returns_matching_resources(self, category, num_resources):
        """
        For any category filter parameter, GET /api/resources/ should return only
        resources where the category field matches the filter value.
        
        Validates: Requirements 6.3
        """
        # Clean up any existing resources from previous tests
        Resource.objects.all().delete()
        
        client = APIClient()
        
        # Create resources with various categories
        categories = ['shelter', 'counseling', 'legal', 'medical', 'hotline', 'support_group']
        created_resources = []
        
        for i in range(num_resources):
            # Assign categories in a round-robin fashion to ensure variety
            resource_category_value = categories[i % len(categories)]
            
            resource = Resource.objects.create(
                name=f"Test Resource {i}",
                category=resource_category_value,
                address=f"{i} Test Street",
                phone=f"555-{1000+i:04d}"
            )
            created_resources.append(resource)
        
        # Make request with category filter
        response = client.get(f'/api/resources/?category={category}')
        
        # Should return 200 OK
        assert response.status_code == 200, f"Expected 200, got {response.status_code}: {response.data}"
        
        # Get the returned resources (handle pagination)
        if isinstance(response.data, dict) and 'results' in response.data:
            # Paginated response
            returned_resources = response.data['results']
        else:
            # Non-paginated response
            returned_resources = response.data
        
        # Property: All returned resources should have the specified category
        for resource in returned_resources:
            assert resource['category'] == category, \
                f"Resource {resource['id']} has category '{resource['category']}', expected '{category}'"
        
        # Property: Count should match the number of resources with that category
        expected_count = sum(1 for r in created_resources if r.category == category)
        assert len(returned_resources) == expected_count, \
            f"Expected {expected_count} resources with category '{category}', got {len(returned_resources)}"
        
        # Property: No resources with other categories should be returned
        all_returned_categories = {r['category'] for r in returned_resources}
        if len(returned_resources) > 0:
            assert all_returned_categories == {category}, \
                f"Only category '{category}' should be returned, got {all_returned_categories}"
    
    # **Feature: survivor-shield-backend, Property 19: Resource response includes required fields**
    @settings(deadline=None, max_examples=100)
    @given(
        name=resource_name(),
        category=resource_category(),
        phone=phone_number()
    )
    def test_resource_response_includes_required_fields(self, name, category, phone):
        """
        For any resource returned by the API, the response should include name, category,
        address, phone, website, and languages fields.
        
        Validates: Requirements 6.4
        """
        client = APIClient()
        
        # Create a resource with all fields
        resource = Resource.objects.create(
            name=name.strip() if name.strip() else "Test Resource",
            category=category,
            address="123 Test Street",
            phone=phone,
            website="https://example.com",
            languages=["English", "Spanish"]
        )
        
        # Retrieve the resource
        response = client.get(f'/api/resources/{resource.id}/')
        
        # Should return 200 OK
        assert response.status_code == 200, f"Expected 200, got {response.status_code}: {response.data}"
        
        resource_data = response.data
        
        # Property: Response must include all required fields
        required_fields = ['id', 'name', 'category', 'address', 'phone', 'website', 'languages']
        for field in required_fields:
            assert field in resource_data, f"Response should include '{field}' field"
        
        # Property: Field values should match what was stored
        assert resource_data['name'] == (name.strip() if name.strip() else "Test Resource")
        assert resource_data['category'] == category
        assert resource_data['address'] == "123 Test Street"
        assert resource_data['phone'] == phone
        assert resource_data['website'] == "https://example.com"
        assert resource_data['languages'] == ["English", "Spanish"]
        
        # Property: ID should be a valid UUID string
        import uuid
        try:
            uuid.UUID(str(resource_data['id']))
        except ValueError:
            pytest.fail(f"Resource ID '{resource_data['id']}' is not a valid UUID")
        
        # Property: created_at should be present and a valid timestamp
        assert 'created_at' in resource_data, "Response should include 'created_at' field"
        assert resource_data['created_at'] is not None, "created_at should not be null"
    
    # **Feature: survivor-shield-backend, Property 20: Admin can create resources**
    @settings(deadline=None, max_examples=100)
    @given(
        name=resource_name(),
        category=resource_category(),
        phone=phone_number(),
        admin_email=valid_email(),
        admin_password=valid_password()
    )
    def test_admin_can_create_resources(self, name, category, phone, admin_email, admin_password):
        """
        For any admin user submitting valid resource data to POST /api/resources/,
        a new Resource record should be created.
        
        Validates: Requirements 6.5
        """
        from authentication.models import User
        
        client = APIClient()
        
        # Create an admin user
        admin_user = User.objects.create_user(
            email=admin_email,
            password=admin_password,
            is_staff=True,
            is_superuser=True,
            is_admin=True
        )
        
        # Authenticate as admin
        login_response = client.post('/api/auth/login/', {
            'email': admin_email,
            'password': admin_password
        }, format='json')
        
        assert login_response.status_code == 200, f"Admin login should succeed, got {login_response.status_code}"
        
        access_token = login_response.data['access']
        client.credentials(HTTP_AUTHORIZATION=f'Bearer {access_token}')
        
        # Prepare resource data
        resource_data = {
            'name': name.strip() if name.strip() else "Test Resource",
            'category': category,
            'address': "123 Admin Street",
            'phone': phone,
            'website': "https://admin-created.example.com",
            'languages': ["English"]
        }
        
        # Count resources before creation
        initial_count = Resource.objects.count()
        
        # Create resource as admin
        response = client.post('/api/resources/', resource_data, format='json')
        
        # Property: Admin should be able to create resources (201 Created)
        assert response.status_code == 201, \
            f"Admin should be able to create resources, got {response.status_code}: {response.data}"
        
        # Property: Response should contain the created resource data
        assert 'id' in response.data, "Response should include resource ID"
        assert response.data['name'] == resource_data['name']
        assert response.data['category'] == resource_data['category']
        assert response.data['address'] == resource_data['address']
        assert response.data['phone'] == resource_data['phone']
        
        # Property: Resource should be created in database
        final_count = Resource.objects.count()
        assert final_count == initial_count + 1, \
            f"Resource count should increase by 1, was {initial_count}, now {final_count}"
        
        # Property: Created resource should be retrievable
        resource_id = response.data['id']
        created_resource = Resource.objects.filter(id=resource_id).first()
        assert created_resource is not None, f"Resource with ID {resource_id} should exist in database"
        assert created_resource.name == resource_data['name']
        assert created_resource.category == resource_data['category']
        
        # Clean up
        admin_user.delete()
