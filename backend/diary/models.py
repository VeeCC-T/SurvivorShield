import uuid
from django.db import models
from django.conf import settings


class DiaryEntry(models.Model):
    """
    Model for storing encrypted diary entries.
    
    The ciphertext field stores client-side encrypted content as base64-encoded text.
    The server never has access to the plaintext or encryption keys, ensuring
    maximum privacy for users.
    """
    id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False,
        help_text="Unique identifier for the diary entry"
    )
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='diary_entries',
        help_text="User who owns this diary entry"
    )
    ciphertext = models.TextField(
        help_text="Base64-encoded encrypted diary content"
    )
    metadata = models.JSONField(
        default=dict,
        blank=True,
        help_text="Non-sensitive metadata about the entry"
    )
    created_at = models.DateTimeField(
        auto_now_add=True,
        help_text="Timestamp when the entry was created"
    )
    
    class Meta:
        db_table = 'diary_entries'
        verbose_name = 'Diary Entry'
        verbose_name_plural = 'Diary Entries'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['user', 'created_at'], name='diary_user_created_idx'),
        ]
    
    def __str__(self):
        return f"Diary Entry {self.id} by {self.user.email}"
