from rest_framework import viewsets, permissions
from drf_spectacular.utils import extend_schema, OpenApiExample
from .models import SafetyPlan
from .serializers import SafetyPlanSerializer
from .permissions import IsOwner


class SafetyPlanViewSet(viewsets.ModelViewSet):
    """
    ViewSet for managing safety plans.
    
    Provides CRUD operations for safety plans with the following endpoints:
    - POST /api/safetyplan/ - Create a new safety plan
    - GET /api/safetyplan/ - List user's own safety plans
    - GET /api/safetyplan/{id}/ - Retrieve a specific safety plan
    - PUT/PATCH /api/safetyplan/{id}/ - Update a safety plan
    - DELETE /api/safetyplan/{id}/ - Delete a safety plan
    
    All endpoints require authentication. Users can only access their own plans.
    
    Authentication: Required (JWT Bearer token)
    
    Safety plans are stored as JSON documents containing emergency contacts,
    safe places, warning signs, coping strategies, and reasons to live.
    """
    serializer_class = SafetyPlanSerializer
    permission_classes = [permissions.IsAuthenticated, IsOwner]
    
    def get_queryset(self):
        """
        Return only safety plans belonging to the authenticated user.
        
        Filters SafetyPlan objects to ensure users can only access their own plans.
        """
        return SafetyPlan.objects.filter(user=self.request.user)
    
    def perform_create(self, serializer):
        """
        Save the safety plan with the authenticated user.
        
        Automatically associates the safety plan with the currently authenticated user.
        """
        serializer.save(user=self.request.user)
    
    @extend_schema(
        summary="Create a new safety plan",
        description="Create a personalized safety plan with emergency contacts, safe places, "
                    "warning signs, coping strategies, and reasons to live.",
        request=SafetyPlanSerializer,
        responses={201: SafetyPlanSerializer},
        examples=[
            OpenApiExample(
                'Create Safety Plan',
                value={
                    'json_content': {
                        'emergency_contacts': [
                            {
                                'name': 'Jane Doe',
                                'phone': '+1-555-0123',
                                'relationship': 'Friend'
                            }
                        ],
                        'safe_places': ['Local library', 'Community center'],
                        'warning_signs': ['Feeling isolated', 'Increased anxiety'],
                        'coping_strategies': ['Deep breathing', 'Call a friend', 'Go for a walk'],
                        'reasons_to_live': ['My family', 'My goals', 'My pets']
                    }
                },
                request_only=True
            )
        ],
        tags=['Safety Plan']
    )
    def create(self, request, *args, **kwargs):
        """
        Create a new safety plan.
        
        Requires authentication. The plan is automatically associated with the
        authenticated user.
        
        Requirements: 10.1, 10.2
        """
        return super().create(request, *args, **kwargs)
    
    @extend_schema(
        summary="List user's safety plans",
        description="Retrieve all safety plans belonging to the authenticated user.",
        responses={200: SafetyPlanSerializer(many=True)},
        tags=['Safety Plan']
    )
    def list(self, request, *args, **kwargs):
        """
        List all safety plans for the authenticated user.
        
        Returns plans ordered by creation date.
        
        Requirements: 10.3
        """
        return super().list(request, *args, **kwargs)
    
    @extend_schema(
        summary="Retrieve a specific safety plan",
        description="Get details of a specific safety plan. Users can only access their own plans.",
        responses={200: SafetyPlanSerializer},
        tags=['Safety Plan']
    )
    def retrieve(self, request, *args, **kwargs):
        """
        Retrieve a specific safety plan.
        
        Returns the complete safety plan JSON content.
        
        Requirements: 10.3
        """
        return super().retrieve(request, *args, **kwargs)
    
    @extend_schema(
        summary="Update a safety plan",
        description="Update an existing safety plan. Users can only update their own plans.",
        request=SafetyPlanSerializer,
        responses={200: SafetyPlanSerializer},
        tags=['Safety Plan']
    )
    def update(self, request, *args, **kwargs):
        """
        Update a safety plan.
        
        Replaces the entire safety plan content.
        
        Requirements: 10.4
        """
        return super().update(request, *args, **kwargs)
    
    @extend_schema(
        summary="Partially update a safety plan",
        description="Partially update a safety plan. Users can only update their own plans.",
        request=SafetyPlanSerializer,
        responses={200: SafetyPlanSerializer},
        tags=['Safety Plan']
    )
    def partial_update(self, request, *args, **kwargs):
        """
        Partially update a safety plan.
        
        Updates only the provided fields.
        
        Requirements: 10.4
        """
        return super().partial_update(request, *args, **kwargs)
    
    @extend_schema(
        summary="Delete a safety plan",
        description="Permanently delete a safety plan. Users can only delete their own plans.",
        responses={204: None},
        tags=['Safety Plan']
    )
    def destroy(self, request, *args, **kwargs):
        """
        Delete a safety plan.
        
        Permanently removes the plan from the database.
        """
        return super().destroy(request, *args, **kwargs)
