from django.db import models
from django.conf import settings
import uuid


class SOSLog(models.Model):
    """
    Model to log SOS alert requests.
    
    Stores emergency alert information including contact preferences,
    location data, and user information (if authenticated).
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='sos_logs'
    )
    contact_preferences = models.JSONField(
        help_text="JSON object containing contact preferences (call_emergency, notify_contacts, share_location)"
    )
    location = models.JSONField(
        help_text="JSON object containing location data (lat, lng)"
    )
    timestamp = models.DateTimeField(auto_now_add=True, db_index=True)

    class Meta:
        ordering = ['-timestamp']
        verbose_name = 'SOS Log'
        verbose_name_plural = 'SOS Logs'
        indexes = [
            models.Index(fields=['-timestamp']),
        ]

    def __str__(self):
        user_info = f"User: {self.user.email}" if self.user else "Anonymous"
        return f"SOS Alert - {user_info} at {self.timestamp}"
