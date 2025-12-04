"""
Basic tests for SafetyPlan model and endpoints.
"""
import pytest
from django.urls import reverse
from rest_framework import status
from authentication.models import User
from safetyplan.models import SafetyPlan


@pytest.mark.django_db
class TestSafetyPlanModel:
    """Test SafetyPlan model functionality."""
    
    def test_create_safety_plan(self):
        """Test creating a safety plan."""
        user = User.objects.create_user(
            email='test@example.com',
            password='testpass123'
        )
        
        plan_content = {
            "emergency_contacts": [
                {"name": "John Doe", "phone": "555-1234", "relationship": "Friend"}
            ],
            "safe_places": ["Library", "Community Center"],
            "warning_signs": ["Feeling overwhelmed", "Isolation"],
            "coping_strategies": ["Deep breathing", "Call a friend"],
            "reasons_to_live": ["Family", "Future goals"]
        }
        
        plan = SafetyPlan.objects.create(
            user=user,
            json_content=plan_content
        )
        
        assert plan.id is not None
        assert plan.user == user
        assert plan.json_content == plan_content
        assert plan.created_at is not None
        assert plan.updated_at is not None
    
    def test_safety_plan_str_representation(self):
        """Test string representation of SafetyPlan."""
        user = User.objects.create_user(
            email='test@example.com',
            password='testpass123'
        )
        
        plan = SafetyPlan.objects.create(
            user=user,
            json_content={"emergency_contacts": [], "safe_places": [], 
                         "warning_signs": [], "coping_strategies": [], 
                         "reasons_to_live": []}
        )
        
        assert str(plan) == f"SafetyPlan {plan.id} for test@example.com"


@pytest.mark.django_db
class TestSafetyPlanEndpoints:
    """Test SafetyPlan API endpoints."""
    
    def test_unauthenticated_cannot_create_plan(self, client):
        """Test that unauthenticated users cannot create safety plans."""
        url = reverse('safetyplan-list')
        data = {
            "json_content": {
                "emergency_contacts": [],
                "safe_places": [],
                "warning_signs": [],
                "coping_strategies": [],
                "reasons_to_live": []
            }
        }
        
        response = client.post(url, data, format='json')
        assert response.status_code == status.HTTP_401_UNAUTHORIZED
    
    def test_authenticated_can_create_plan(self, authenticated_client):
        """Test that authenticated users can create safety plans."""
        url = reverse('safetyplan-list')
        data = {
            "json_content": {
                "emergency_contacts": [
                    {"name": "Jane Doe", "phone": "555-5678", "relationship": "Sister"}
                ],
                "safe_places": ["Home", "Park"],
                "warning_signs": ["Anxiety", "Stress"],
                "coping_strategies": ["Meditation", "Exercise"],
                "reasons_to_live": ["Pets", "Career"]
            }
        }
        
        response = authenticated_client.post(url, data, format='json')
        assert response.status_code == status.HTTP_201_CREATED
        assert 'id' in response.data
        assert response.data['json_content'] == data['json_content']
    
    def test_user_can_list_own_plans(self, authenticated_client, user):
        """Test that users can list their own safety plans."""
        # Create a safety plan for the user
        SafetyPlan.objects.create(
            user=user,
            json_content={
                "emergency_contacts": [],
                "safe_places": [],
                "warning_signs": [],
                "coping_strategies": [],
                "reasons_to_live": []
            }
        )
        
        url = reverse('safetyplan-list')
        response = authenticated_client.get(url)
        
        assert response.status_code == status.HTTP_200_OK
        assert len(response.data['results']) == 1
    
    def test_user_cannot_access_other_user_plan(self, authenticated_client):
        """Test that users cannot access other users' safety plans."""
        # Create another user and their plan
        other_user = User.objects.create_user(
            email='other@example.com',
            password='otherpass123'
        )
        
        other_plan = SafetyPlan.objects.create(
            user=other_user,
            json_content={
                "emergency_contacts": [],
                "safe_places": [],
                "warning_signs": [],
                "coping_strategies": [],
                "reasons_to_live": []
            }
        )
        
        url = reverse('safetyplan-detail', kwargs={'pk': other_plan.id})
        response = authenticated_client.get(url)
        
        # Should return 404 because the plan is not in the user's queryset
        assert response.status_code == status.HTTP_404_NOT_FOUND
    
    def test_user_can_update_own_plan(self, authenticated_client, user):
        """Test that users can update their own safety plans."""
        plan = SafetyPlan.objects.create(
            user=user,
            json_content={
                "emergency_contacts": [],
                "safe_places": [],
                "warning_signs": [],
                "coping_strategies": [],
                "reasons_to_live": []
            }
        )
        
        url = reverse('safetyplan-detail', kwargs={'pk': plan.id})
        updated_data = {
            "json_content": {
                "emergency_contacts": [
                    {"name": "Updated Contact", "phone": "555-9999", "relationship": "Friend"}
                ],
                "safe_places": ["Updated Place"],
                "warning_signs": ["Updated Sign"],
                "coping_strategies": ["Updated Strategy"],
                "reasons_to_live": ["Updated Reason"]
            }
        }
        
        response = authenticated_client.put(url, updated_data, format='json')
        assert response.status_code == status.HTTP_200_OK
        assert response.data['json_content'] == updated_data['json_content']
    
    def test_user_can_delete_own_plan(self, authenticated_client, user):
        """Test that users can delete their own safety plans."""
        plan = SafetyPlan.objects.create(
            user=user,
            json_content={
                "emergency_contacts": [],
                "safe_places": [],
                "warning_signs": [],
                "coping_strategies": [],
                "reasons_to_live": []
            }
        )
        
        url = reverse('safetyplan-detail', kwargs={'pk': plan.id})
        response = authenticated_client.delete(url)
        
        assert response.status_code == status.HTTP_204_NO_CONTENT
        assert not SafetyPlan.objects.filter(id=plan.id).exists()
    
    def test_plan_requires_all_fields(self, authenticated_client):
        """Test that safety plan validation requires all fields."""
        url = reverse('safetyplan-list')
        
        # Missing required fields
        incomplete_data = {
            "json_content": {
                "emergency_contacts": []
            }
        }
        
        response = authenticated_client.post(url, incomplete_data, format='json')
        assert response.status_code == status.HTTP_400_BAD_REQUEST
        assert 'json_content' in response.data
    
    def test_emergency_contacts_validation(self, authenticated_client):
        """Test that emergency contacts are validated properly."""
        url = reverse('safetyplan-list')
        
        # Invalid emergency contact structure
        invalid_data = {
            "json_content": {
                "emergency_contacts": [
                    {"name": "John"}  # Missing phone and relationship
                ],
                "safe_places": [],
                "warning_signs": [],
                "coping_strategies": [],
                "reasons_to_live": []
            }
        }
        
        response = authenticated_client.post(url, invalid_data, format='json')
        assert response.status_code == status.HTTP_400_BAD_REQUEST
        assert 'json_content' in response.data
