from django.contrib import admin
from .models import SafetyPlan


@admin.register(SafetyPlan)
class SafetyPlanAdmin(admin.ModelAdmin):
    """
    Admin interface for SafetyPlan model.
    """
    list_display = ['id', 'user', 'created_at', 'updated_at']
    list_filter = ['created_at', 'updated_at']
    search_fields = ['user__email']
    readonly_fields = ['id', 'created_at', 'updated_at']
    ordering = ['-created_at']
