"""
Django admin configuration for AI Chat models.
"""
from django.contrib import admin
from .models import ChatSession


@admin.register(ChatSession)
class ChatSessionAdmin(admin.ModelAdmin):
    """
    Admin interface for ChatSession model.
    """
    list_display = ['id', 'user', 'message_count', 'created_at', 'updated_at']
    list_filter = ['created_at', 'updated_at']
    search_fields = ['id', 'user__email']
    readonly_fields = ['id', 'created_at', 'updated_at']
    
    def message_count(self, obj):
        """Display the number of messages in the session."""
        return len(obj.messages)
    message_count.short_description = 'Messages'
    
    def has_add_permission(self, request):
        """Disable manual creation of chat sessions."""
        return False
