"""
Pytest configuration and fixtures for SurvivorShield backend tests.
"""
import pytest
from hypothesis import settings, strategies as st
from rest_framework.test import APIClient
from rest_framework_simplejwt.tokens import RefreshToken

# Configure Hypothesis to run minimum 100 iterations
# Suppress too_slow health check as database operations can be slow
from hypothesis import HealthCheck
settings.register_profile(
    "default", 
    max_examples=100, 
    deadline=None,
    suppress_health_check=[HealthCheck.too_slow]
)
settings.load_profile("default")

# Custom Hypothesis strategies for models
@st.composite
def user_data(draw):
    """Generate valid user data for testing."""
    username = draw(st.text(min_size=3, max_size=30, alphabet=st.characters(
        whitelist_categories=('Lu', 'Ll', 'Nd'), 
        whitelist_characters='_'
    )))
    email = draw(st.emails())
    password = draw(st.text(min_size=8, max_size=128))
    return {
        'email': email,
        'password': password,
        'username': username
    }


@st.composite
def report_data(draw):
    """Generate valid report data for testing."""
    title = draw(st.text(min_size=1, max_size=255))
    description = draw(st.text(min_size=1, max_size=5000))
    location = draw(st.one_of(st.none(), st.text(min_size=1, max_size=255)))
    tags = draw(st.lists(st.text(min_size=1, max_size=50), max_size=10))
    return {
        'title': title,
        'description': description,
        'location': location,
        'tags': tags
    }


@st.composite
def resource_data(draw):
    """Generate valid resource data for testing."""
    name = draw(st.text(min_size=1, max_size=255))
    category = draw(st.sampled_from([
        'shelter', 'legal', 'medical', 'counseling', 'hotline', 'other'
    ]))
    address = draw(st.text(min_size=1, max_size=500))
    lat = draw(st.floats(min_value=-90, max_value=90, allow_nan=False, allow_infinity=False))
    lng = draw(st.floats(min_value=-180, max_value=180, allow_nan=False, allow_infinity=False))
    phone = draw(st.text(min_size=10, max_size=20, alphabet=st.characters(
        whitelist_categories=('Nd',), 
        whitelist_characters='+- ()'
    )))
    languages = draw(st.lists(st.sampled_from(['en', 'es', 'fr', 'de', 'zh']), max_size=5))
    return {
        'name': name,
        'category': category,
        'address': address,
        'lat': lat,
        'lng': lng,
        'phone': phone,
        'languages': languages
    }


@st.composite
def diary_entry_data(draw):
    """Generate valid diary entry data for testing."""
    # Generate base64-like ciphertext
    ciphertext = draw(st.text(min_size=1, max_size=10000, alphabet=st.characters(
        whitelist_categories=('Lu', 'Ll', 'Nd'),
        whitelist_characters='+/='
    )))
    metadata = draw(st.dictionaries(
        st.text(min_size=1, max_size=50),
        st.text(min_size=1, max_size=100),
        max_size=5
    ))
    return {
        'ciphertext': ciphertext,
        'metadata': metadata
    }


@st.composite
def safety_plan_data(draw):
    """Generate valid safety plan data for testing."""
    emergency_contacts = draw(st.lists(
        st.fixed_dictionaries({
            'name': st.text(min_size=1, max_size=100),
            'phone': st.text(min_size=10, max_size=20),
            'relationship': st.text(min_size=1, max_size=50)
        }),
        min_size=1,
        max_size=5
    ))
    safe_places = draw(st.lists(st.text(min_size=1, max_size=200), min_size=1, max_size=5))
    warning_signs = draw(st.lists(st.text(min_size=1, max_size=200), max_size=10))
    coping_strategies = draw(st.lists(st.text(min_size=1, max_size=200), max_size=10))
    reasons_to_live = draw(st.lists(st.text(min_size=1, max_size=200), max_size=10))
    
    return {
        'json_content': {
            'emergency_contacts': emergency_contacts,
            'safe_places': safe_places,
            'warning_signs': warning_signs,
            'coping_strategies': coping_strategies,
            'reasons_to_live': reasons_to_live
        }
    }


def pytest_configure(config):
    """Configure pytest with custom settings."""
    from django.conf import settings as django_settings
    
    # Override database to use SQLite for tests
    django_settings.DATABASES = {
        'default': {
            'ENGINE': 'django.db.backends.sqlite3',
            'NAME': ':memory:',
        }
    }


@pytest.fixture
def user(db):
    """Create a regular user for testing."""
    from authentication.models import User
    return User.objects.create_user(
        email='user@example.com',
        password='testpass123'
    )


@pytest.fixture
def admin_user(db):
    """Create an admin user for testing."""
    from authentication.models import User
    return User.objects.create_user(
        email='admin@example.com',
        password='adminpass123',
        is_staff=True,
        is_superuser=True,
        is_admin=True
    )


@pytest.fixture
def another_user(db):
    """Create another regular user for cross-user testing."""
    from authentication.models import User
    return User.objects.create_user(
        email='another@example.com',
        password='testpass123'
    )


@pytest.fixture
def client():
    """Create an unauthenticated API client."""
    return APIClient()


@pytest.fixture
def authenticated_client(user):
    """Create an authenticated API client with regular user."""
    client = APIClient()
    refresh = RefreshToken.for_user(user)
    client.credentials(HTTP_AUTHORIZATION=f'Bearer {refresh.access_token}')
    return client


@pytest.fixture
def admin_client(admin_user):
    """Create an authenticated API client with admin user."""
    client = APIClient()
    refresh = RefreshToken.for_user(admin_user)
    client.credentials(HTTP_AUTHORIZATION=f'Bearer {refresh.access_token}')
    return client


@pytest.fixture
def another_authenticated_client(another_user):
    """Create an authenticated API client with another user for cross-user testing."""
    client = APIClient()
    refresh = RefreshToken.for_user(another_user)
    client.credentials(HTTP_AUTHORIZATION=f'Bearer {refresh.access_token}')
    return client


@pytest.fixture
def report(db, user):
    """Create a sample report for testing."""
    from reports.models import Report
    return Report.objects.create(
        user=user,
        title='Test Report',
        description='This is a test report description',
        location='Test Location',
        tags=['test', 'sample']
    )


@pytest.fixture
def anonymous_report(db):
    """Create an anonymous report (no user) for testing."""
    from reports.models import Report
    return Report.objects.create(
        user=None,
        title='Anonymous Report',
        description='This is an anonymous report',
        location='Unknown Location',
        tags=['anonymous']
    )


@pytest.fixture
def resource(db):
    """Create a sample resource for testing."""
    from resources.models import Resource
    return Resource.objects.create(
        name='Test Shelter',
        category='shelter',
        address='123 Test St, Test City, TC 12345',
        lat=40.7128,
        lng=-74.0060,
        phone='+1-555-0100',
        website='https://test-shelter.example.com',
        languages=['en', 'es']
    )


@pytest.fixture
def multiple_resources(db):
    """Create multiple resources at different locations for geo-filtering tests."""
    from resources.models import Resource
    resources = [
        Resource.objects.create(
            name='Nearby Shelter',
            category='shelter',
            address='100 Near St',
            lat=40.7128,  # New York
            lng=-74.0060,
            phone='+1-555-0101',
            languages=['en']
        ),
        Resource.objects.create(
            name='Far Shelter',
            category='shelter',
            address='200 Far Ave',
            lat=34.0522,  # Los Angeles
            lng=-118.2437,
            phone='+1-555-0102',
            languages=['en', 'es']
        ),
        Resource.objects.create(
            name='Legal Aid Center',
            category='legal',
            address='300 Legal Blvd',
            lat=40.7589,  # Near New York
            lng=-73.9851,
            phone='+1-555-0103',
            languages=['en']
        ),
    ]
    return resources


@pytest.fixture
def diary_entry(db, user):
    """Create a sample diary entry for testing."""
    from diary.models import DiaryEntry
    return DiaryEntry.objects.create(
        user=user,
        ciphertext='VGhpcyBpcyBhIHRlc3QgY2lwaGVydGV4dA==',  # Base64 encoded test
        metadata={'mood': 'calm', 'tags': ['test']}
    )


@pytest.fixture
def safety_plan(db, user):
    """Create a sample safety plan for testing."""
    from safetyplan.models import SafetyPlan
    return SafetyPlan.objects.create(
        user=user,
        json_content={
            'emergency_contacts': [
                {'name': 'Emergency Contact', 'phone': '+1-555-0200', 'relationship': 'friend'}
            ],
            'safe_places': ['Library', 'Community Center'],
            'warning_signs': ['Feeling overwhelmed'],
            'coping_strategies': ['Deep breathing', 'Call a friend'],
            'reasons_to_live': ['Family', 'Future goals']
        }
    )


@pytest.fixture
def chat_session(db, user):
    """Create a sample chat session for testing."""
    from aichat.models import ChatSession
    return ChatSession.objects.create(
        user=user,
        messages=[
            {'role': 'user', 'content': 'Hello', 'timestamp': '2024-01-01T12:00:00Z'},
            {'role': 'assistant', 'content': 'Hi, how can I help?', 'timestamp': '2024-01-01T12:00:01Z'}
        ]
    )


@pytest.fixture
def sos_log(db, user):
    """Create a sample SOS log for testing."""
    from sos.models import SOSLog
    return SOSLog.objects.create(
        user=user,
        contact_preferences={
            'call_emergency': True,
            'notify_contacts': ['contact1'],
            'share_location': True
        },
        location={'lat': 40.7128, 'lng': -74.0060}
    )
