"""
Custom permissions for Resource endpoints.
"""
from rest_framework import permissions


class IsAdminOrReadOnly(permissions.BasePermission):
    """
    Custom permission to allow:
    - Anyone (including anonymous users) to view resources (GET)
    - Only admin users to create, update, or delete resources (POST, PUT, PATCH, DELETE)
    """
    
    def has_permission(self, request, view):
        # Allow GET requests from anyone (anonymous or authenticated)
        if request.method in permissions.SAFE_METHODS:
            return True
        
        # For write operations (POST, PUT, PATCH, DELETE), require admin
        return request.user and request.user.is_authenticated and request.user.is_admin
