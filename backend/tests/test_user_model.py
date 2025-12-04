"""
Unit tests for the custom User model.

These tests verify the basic functionality of the User model including:
- Model creation with required fields
- Email uniqueness constraint
- UUID primary key generation
- USERNAME_FIELD configuration
"""
import pytest
from django.db import IntegrityError
from authentication.models import User


@pytest.mark.django_db
class TestUserModel:
    """Test suite for User model."""
    
    def test_create_user_with_email(self):
        """Test creating a user with email and password."""
        user = User.objects.create_user(
            email='test@example.com',
            password='testpass123'
        )
        
        assert user.email == 'test@example.com'
        assert user.check_password('testpass123')
        assert user.id is not None
        assert user.created_at is not None
        assert user.is_admin is False
        assert user.is_active is True
    
    def test_user_email_is_unique(self):
        """Test that email field enforces uniqueness."""
        User.objects.create_user(
            email='test@example.com',
            password='testpass123'
        )
        
        with pytest.raises(IntegrityError):
            User.objects.create_user(
                email='test@example.com',
                password='anotherpass456'
            )
    
    def test_user_has_uuid_primary_key(self):
        """Test that user ID is a UUID."""
        user = User.objects.create_user(
            email='test@example.com',
            password='testpass123'
        )
        
        # UUID should be a string representation of UUID
        assert isinstance(user.id, type(user.id))
        assert len(str(user.id)) == 36  # UUID string length with hyphens
    
    def test_user_str_representation(self):
        """Test the string representation of User."""
        user = User.objects.create_user(
            email='test@example.com',
            password='testpass123'
        )
        
        assert str(user) == 'test@example.com'
    
    def test_create_admin_user(self):
        """Test creating a user with admin privileges."""
        user = User.objects.create_user(
            email='admin@example.com',
            password='adminpass123',
            is_admin=True
        )
        
        assert user.is_admin is True
        assert user.email == 'admin@example.com'
    
    def test_username_field_is_email(self):
        """Test that USERNAME_FIELD is set to email."""
        assert User.USERNAME_FIELD == 'email'
    
    def test_required_fields_empty(self):
        """Test that REQUIRED_FIELDS is empty (email is USERNAME_FIELD)."""
        assert User.REQUIRED_FIELDS == []
