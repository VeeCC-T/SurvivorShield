"""
Django admin configuration for Resource model.
"""
import csv
from django.contrib import admin
from django.http import HttpResponse
from django.utils import timezone
from .models import Resource


def export_resources_csv(modeladmin, request, queryset):
    """
    Export selected resources to CSV format.
    """
    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = f'attachment; filename="resources_{timezone.now().strftime("%Y%m%d_%H%M%S")}.csv"'
    
    writer = csv.writer(response)
    # Write header
    writer.writerow([
        'ID', 'Name', 'Category', 'Address', 'Latitude', 'Longitude',
        'Phone', 'Website', 'Languages', 'Created At'
    ])
    
    # Write data rows
    for resource in queryset:
        writer.writerow([
            str(resource.id),
            resource.name,
            resource.category,
            resource.address,
            str(resource.lat) if resource.lat else '',
            str(resource.lng) if resource.lng else '',
            resource.phone,
            resource.website or '',
            ', '.join(resource.languages) if resource.languages else '',
            resource.created_at.strftime('%Y-%m-%d %H:%M:%S')
        ])
    
    return response

export_resources_csv.short_description = "Export selected resources to CSV"


def duplicate_resources(modeladmin, request, queryset):
    """
    Duplicate selected resources.
    """
    count = 0
    for resource in queryset:
        resource.pk = None
        resource.id = None
        resource.name = f"{resource.name} (Copy)"
        resource.save()
        count += 1
    
    modeladmin.message_user(
        request,
        f'{count} resource(s) duplicated successfully.'
    )

duplicate_resources.short_description = "Duplicate selected resources"


@admin.register(Resource)
class ResourceAdmin(admin.ModelAdmin):
    """
    Admin interface for Resource model.
    
    Provides list display, filtering, bulk actions, and CSV export.
    Requirements: 5.1
    """
    # Configure list display
    list_display = [
        'name', 
        'category', 
        'phone', 
        'location_display',
        'languages_display',
        'created_at'
    ]
    
    # Add filters for category and location
    list_filter = [
        'category',
        ('created_at', admin.DateFieldListFilter),
    ]
    
    search_fields = ['name', 'category', 'address', 'phone']
    
    # Read-only fields
    readonly_fields = ['id', 'created_at']
    
    # Add bulk actions: CSV export and duplicate
    actions = [export_resources_csv, duplicate_resources]
    
    fieldsets = (
        ('Basic Information', {
            'fields': ('id', 'name', 'category', 'phone', 'website')
        }),
        ('Location', {
            'fields': ('address', 'lat', 'lng')
        }),
        ('Additional Information', {
            'fields': ('languages',)
        }),
        ('Metadata', {
            'fields': ('created_at',),
            'classes': ('collapse',)
        }),
    )
    
    def location_display(self, obj):
        """
        Display location coordinates if available.
        """
        if obj.lat and obj.lng:
            return f"{obj.lat}, {obj.lng}"
        return "No coordinates"
    location_display.short_description = 'Coordinates'
    
    def languages_display(self, obj):
        """
        Display languages as comma-separated string.
        """
        if obj.languages:
            return ', '.join(obj.languages)
        return "Not specified"
    languages_display.short_description = 'Languages'
    
    def get_readonly_fields(self, request, obj=None):
        """
        Make certain fields read-only.
        """
        return self.readonly_fields
