from rest_framework import permissions


class IsOwner(permissions.BasePermission):
    """
    Custom permission to only allow owners of a diary entry to access it.
    """
    
    def has_object_permission(self, request, view, obj):
        """
        Check if the user owns the diary entry.
        """
        return obj.user == request.user
