import uuid
from django.db import models
from django.conf import settings


class SafetyPlan(models.Model):
    """
    Model for storing user safety plans as JSON.
    
    Safety plans contain emergency procedures, contacts, and coping strategies.
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='safety_plans'
    )
    json_content = models.JSONField(
        help_text="Safety plan content stored as JSON"
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'safetyplan_safetyplan'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['user'], name='safetyplan_user_idx'),
        ]

    def __str__(self):
        return f"SafetyPlan {self.id} for {self.user.email}"
