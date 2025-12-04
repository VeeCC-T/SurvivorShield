"""
Custom permissions for Report endpoints.
"""
from rest_framework import permissions


class IsAdminOrCreateOnly(permissions.BasePermission):
    """
    Custom permission to allow:
    - Anyone (including anonymous users) to create reports (POST)
    - Only admin users to list or retrieve reports (GET)
    """
    
    def has_permission(self, request, view):
        # Allow POST requests from anyone (anonymous or authenticated)
        if request.method == 'POST':
            return True
        
        # For GET requests (list and retrieve), require admin
        if request.method == 'GET':
            return request.user and request.user.is_authenticated and request.user.is_admin
        
        # Deny all other methods (PUT, PATCH, DELETE)
        return False
