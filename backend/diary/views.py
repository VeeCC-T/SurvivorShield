from rest_framework import viewsets, permissions
from rest_framework.exceptions import PermissionDenied
from drf_spectacular.utils import extend_schema, OpenApiExample
from .models import DiaryEntry
from .serializers import DiaryEntrySerializer
from .permissions import IsOwner


class DiaryEntryViewSet(viewsets.ModelViewSet):
    """
    ViewSet for managing diary entries.
    
    Provides CRUD operations for diary entries with the following endpoints:
    - POST /api/diary/ - Create a new diary entry
    - GET /api/diary/ - List user's own diary entries
    - GET /api/diary/{id}/ - Retrieve a specific diary entry
    - DELETE /api/diary/{id}/ - Delete a diary entry
    
    All endpoints require authentication. Users can only access their own entries.
    
    Authentication: Required (JWT Bearer token)
    
    The diary entries store encrypted ciphertext. The server never has access
    to the plaintext content - encryption/decryption happens client-side.
    """
    serializer_class = DiaryEntrySerializer
    permission_classes = [permissions.IsAuthenticated, IsOwner]
    
    def get_queryset(self):
        """
        Return only diary entries belonging to the authenticated user.
        
        Filters DiaryEntry objects to ensure users can only access their own entries.
        """
        return DiaryEntry.objects.filter(user=self.request.user)
    
    def perform_create(self, serializer):
        """
        Save the diary entry with the authenticated user.
        
        Automatically associates the diary entry with the currently authenticated user.
        """
        serializer.save(user=self.request.user)
    
    @extend_schema(
        summary="Create a new diary entry",
        description="Store an encrypted diary entry. The ciphertext should be encrypted "
                    "client-side before transmission. The server stores the ciphertext "
                    "without decryption.",
        request=DiaryEntrySerializer,
        responses={201: DiaryEntrySerializer},
        examples=[
            OpenApiExample(
                'Create Diary Entry',
                value={
                    'ciphertext': 'base64_encoded_encrypted_content_here',
                    'metadata': {
                        'mood': 'calm',
                        'tags': ['reflection', 'progress']
                    }
                },
                request_only=True
            )
        ],
        tags=['Diary']
    )
    def create(self, request, *args, **kwargs):
        """
        Create a new diary entry.
        
        Requires authentication. The entry is automatically associated with the
        authenticated user.
        
        Requirements: 7.1, 7.5
        """
        return super().create(request, *args, **kwargs)
    
    @extend_schema(
        summary="List user's diary entries",
        description="Retrieve all diary entries belonging to the authenticated user, "
                    "ordered by creation date (newest first).",
        responses={200: DiaryEntrySerializer(many=True)},
        tags=['Diary']
    )
    def list(self, request, *args, **kwargs):
        """
        List all diary entries for the authenticated user.
        
        Returns entries ordered by created_at timestamp in descending order.
        
        Requirements: 7.2
        """
        return super().list(request, *args, **kwargs)
    
    @extend_schema(
        summary="Retrieve a specific diary entry",
        description="Get details of a specific diary entry. Users can only access "
                    "their own entries.",
        responses={200: DiaryEntrySerializer},
        tags=['Diary']
    )
    def retrieve(self, request, *args, **kwargs):
        """
        Retrieve a specific diary entry.
        
        Returns the ciphertext exactly as stored for client-side decryption.
        
        Requirements: 7.2, 7.4
        """
        return super().retrieve(request, *args, **kwargs)
    
    @extend_schema(
        summary="Delete a diary entry",
        description="Permanently delete a diary entry. Users can only delete their own entries.",
        responses={204: None},
        tags=['Diary']
    )
    def destroy(self, request, *args, **kwargs):
        """
        Delete a diary entry.
        
        Permanently removes the entry from the database.
        
        Requirements: 7.4
        """
        return super().destroy(request, *args, **kwargs)
