import uuid
from django.db import models
from django.conf import settings


class Report(models.Model):
    """
    Report model for storing incident reports.
    
    Supports both anonymous and authenticated submissions.
    Files are stored separately and paths are stored in the attachments JSON field.
    """
    id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False,
        help_text="Unique identifier for the report"
    )
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='reports',
        help_text="User who submitted the report (null for anonymous reports)"
    )
    title = models.CharField(
        max_length=255,
        help_text="Title of the report"
    )
    description = models.TextField(
        help_text="Detailed description of the incident"
    )
    attachments = models.JSONField(
        default=list,
        blank=True,
        help_text="List of file paths for uploaded attachments"
    )
    location = models.CharField(
        max_length=255,
        null=True,
        blank=True,
        help_text="Optional location information"
    )
    timestamp = models.DateTimeField(
        auto_now_add=True,
        db_index=True,
        help_text="Timestamp when the report was created"
    )
    tags = models.JSONField(
        default=list,
        blank=True,
        help_text="List of tags for categorizing the report"
    )
    reviewed_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='reviewed_reports',
        db_index=True,
        help_text="Admin user who reviewed this report"
    )
    created_at = models.DateTimeField(
        auto_now_add=True,
        help_text="Timestamp when the record was created"
    )
    
    class Meta:
        db_table = 'reports'
        verbose_name = 'Report'
        verbose_name_plural = 'Reports'
        ordering = ['-timestamp']
        indexes = [
            models.Index(fields=['-timestamp'], name='report_timestamp_idx'),
            models.Index(fields=['reviewed_by'], name='report_reviewed_by_idx'),
        ]
    
    def __str__(self):
        return f"Report: {self.title} ({self.timestamp.strftime('%Y-%m-%d')})"
