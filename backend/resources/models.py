import uuid
from django.db import models


class Resource(models.Model):
    """
    Resource model for storing support services and organizations.
    
    Includes geolocation data for distance-based filtering and
    multilingual support information.
    """
    id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False,
        help_text="Unique identifier for the resource"
    )
    name = models.CharField(
        max_length=255,
        help_text="Name of the resource or organization"
    )
    category = models.CharField(
        max_length=100,
        db_index=True,
        help_text="Category of the resource (e.g., shelter, counseling, legal)"
    )
    address = models.TextField(
        help_text="Physical address of the resource"
    )
    lat = models.DecimalField(
        max_digits=9,
        decimal_places=6,
        null=True,
        blank=True,
        help_text="Latitude coordinate for geolocation"
    )
    lng = models.DecimalField(
        max_digits=9,
        decimal_places=6,
        null=True,
        blank=True,
        help_text="Longitude coordinate for geolocation"
    )
    phone = models.CharField(
        max_length=20,
        help_text="Contact phone number"
    )
    website = models.URLField(
        blank=True,
        help_text="Website URL"
    )
    languages = models.JSONField(
        default=list,
        blank=True,
        help_text="List of languages supported by the resource"
    )
    created_at = models.DateTimeField(
        auto_now_add=True,
        help_text="Timestamp when the resource was created"
    )
    
    class Meta:
        db_table = 'resources'
        verbose_name = 'Resource'
        verbose_name_plural = 'Resources'
        ordering = ['name']
        indexes = [
            models.Index(fields=['category'], name='resource_category_idx'),
            models.Index(fields=['lat', 'lng'], name='resource_location_idx'),
        ]
    
    def __str__(self):
        return f"{self.name} ({self.category})"
