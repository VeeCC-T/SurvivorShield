import uuid
from django.db import models
from django.conf import settings


class ChatSession(models.Model):
    """
    Stores AI chat conversation sessions.
    
    Messages are stored as JSON with format:
    [
        {"role": "user", "content": "...", "timestamp": "..."},
        {"role": "assistant", "content": "...", "timestamp": "..."}
    ]
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='chat_sessions'
    )
    messages = models.JSONField(default=list)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        indexes = [
            models.Index(fields=['user']),
        ]
        ordering = ['-updated_at']

    def __str__(self):
        user_str = self.user.email if self.user else "Anonymous"
        return f"ChatSession {self.id} - {user_str}"
