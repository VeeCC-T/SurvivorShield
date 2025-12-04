"""
Django admin configuration for Report model.
"""
import csv
from django.contrib import admin
from django.http import HttpResponse
from django.utils import timezone
from .models import Report


def export_reports_csv(modeladmin, request, queryset):
    """
    Export selected reports to CSV format.
    """
    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = f'attachment; filename="reports_{timezone.now().strftime("%Y%m%d_%H%M%S")}.csv"'
    
    writer = csv.writer(response)
    # Write header
    writer.writerow([
        'ID', 'Title', 'Description', 'User Email', 'Location', 
        'Timestamp', 'Tags', 'Reviewed By', 'Created At', 'Attachments Count'
    ])
    
    # Write data rows
    for report in queryset:
        writer.writerow([
            str(report.id),
            report.title,
            report.description,
            report.user.email if report.user else 'Anonymous',
            report.location or '',
            report.timestamp.strftime('%Y-%m-%d %H:%M:%S'),
            ', '.join(report.tags) if report.tags else '',
            report.reviewed_by.email if report.reviewed_by else 'Not Reviewed',
            report.created_at.strftime('%Y-%m-%d %H:%M:%S'),
            len(report.attachments) if report.attachments else 0
        ])
    
    return response

export_reports_csv.short_description = "Export selected reports to CSV"


def mark_as_reviewed(modeladmin, request, queryset):
    """
    Mark selected reports as reviewed by the current admin user.
    Requirements: 5.4
    """
    updated_count = queryset.update(reviewed_by=request.user)
    modeladmin.message_user(
        request,
        f'{updated_count} report(s) marked as reviewed by {request.user.email}.'
    )

mark_as_reviewed.short_description = "Mark selected reports as reviewed"


@admin.register(Report)
class ReportAdmin(admin.ModelAdmin):
    """
    Admin interface for Report model.
    
    Provides list display, filtering, CSV export, and read-only fields for sensitive data.
    Requirements: 5.1, 5.2, 5.3
    """
    # Configure list display with title, timestamp, reviewed_by as required
    list_display = ['title', 'timestamp', 'reviewed_by', 'user_display', 'location', 'attachments_count']
    
    # Add filters for date and reviewed status as required
    list_filter = [
        'timestamp',
        'reviewed_by',
        ('timestamp', admin.DateFieldListFilter),
        ('reviewed_by', admin.RelatedOnlyFieldListFilter),
    ]
    
    search_fields = ['title', 'description', 'location', 'user__email']
    
    # Make sensitive fields read-only as required
    readonly_fields = [
        'id', 'timestamp', 'created_at', 'attachments', 'user'
    ]
    
    # Add CSV export action and mark as reviewed action as required
    actions = [export_reports_csv, mark_as_reviewed]
    
    fieldsets = (
        ('Report Information', {
            'fields': ('id', 'title', 'description', 'location', 'tags')
        }),
        ('User Information', {
            'fields': ('user', 'reviewed_by')
        }),
        ('Attachments', {
            'fields': ('attachments',),
            'classes': ('collapse',)
        }),
        ('Timestamps', {
            'fields': ('timestamp', 'created_at'),
            'classes': ('collapse',)
        }),
    )
    
    def user_display(self, obj):
        """
        Display user email or 'Anonymous' for anonymous reports.
        """
        return obj.user.email if obj.user else 'Anonymous'
    user_display.short_description = 'User'
    user_display.admin_order_field = 'user__email'
    
    def attachments_count(self, obj):
        """
        Display the number of attachments.
        """
        return len(obj.attachments) if obj.attachments else 0
    attachments_count.short_description = 'Attachments'
    
    def get_readonly_fields(self, request, obj=None):
        """
        Make certain fields read-only to protect sensitive data.
        """
        if obj:  # Editing an existing object
            # Keep user field read-only to prevent tampering
            return self.readonly_fields
        return self.readonly_fields
    
    def save_model(self, request, obj, form, change):
        """
        Override save to automatically set reviewed_by when admin saves a report.
        Requirements: 5.4
        """
        if change and 'reviewed_by' in form.changed_data and obj.reviewed_by:
            # If reviewed_by field was changed and set to a user, keep that value
            pass
        elif change and obj.reviewed_by is None:
            # If report is being updated and not yet reviewed, mark as reviewed by current admin
            obj.reviewed_by = request.user
        
        super().save_model(request, obj, form, change)
