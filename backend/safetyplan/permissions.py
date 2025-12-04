from rest_framework import permissions


class IsOwner(permissions.BasePermission):
    """
    Custom permission to only allow owners of a safety plan to access it.
    """
    
    def has_object_permission(self, request, view, obj):
        """
        Check if the user owns the safety plan.
        """
        return obj.user == request.user
