from django.contrib import admin
from .models import SOSLog


@admin.register(SOSLog)
class SOSLogAdmin(admin.ModelAdmin):
    """
    Admin interface for SOSLog model.
    
    Provides read-only view of SOS alerts for monitoring and audit purposes.
    """
    list_display = ['id', 'user', 'timestamp', 'get_location_summary']
    list_filter = ['timestamp']
    search_fields = ['user__email', 'id']
    readonly_fields = [
        'id', 'user', 'contact_preferences', 'location', 'timestamp'
    ]
    ordering = ['-timestamp']
    
    def get_location_summary(self, obj):
        """Display a summary of the location data."""
        if obj.location:
            lat = obj.location.get('lat', 'N/A')
            lng = obj.location.get('lng', 'N/A')
            return f"({lat}, {lng})"
        return "No location"
    get_location_summary.short_description = 'Location'
    
    def has_add_permission(self, request):
        """Disable adding SOS logs through admin (they should come from API)."""
        return False
    
    def has_delete_permission(self, request, obj=None):
        """Disable deleting SOS logs (for audit trail)."""
        return False
