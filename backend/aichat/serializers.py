"""
Serializers for AI Chat endpoints.
"""
from rest_framework import serializers
from .models import ChatSession


class ChatMessageSerializer(serializers.Serializer):
    """
    Serializer for chat message requests.
    """
    message = serializers.CharField(
        required=True,
        allow_blank=False,
        max_length=2000,
        help_text="User's message to the AI assistant"
    )
    session_id = serializers.UUIDField(
        required=False,
        allow_null=True,
        help_text="Optional session ID to continue an existing conversation"
    )

    def validate_message(self, value):
        """
        Validate that message is not empty or just whitespace.
        """
        if not value or not value.strip():
            raise serializers.ValidationError("Message cannot be empty")
        return value.strip()


class ChatResponseSerializer(serializers.Serializer):
    """
    Serializer for chat response.
    """
    session_id = serializers.UUIDField(
        help_text="Session ID for this conversation"
    )
    message = serializers.CharField(
        help_text="User's message"
    )
    response = serializers.CharField(
        help_text="AI assistant's response"
    )
    timestamp = serializers.DateTimeField(
        help_text="Timestamp of the response"
    )


class ChatSessionSerializer(serializers.ModelSerializer):
    """
    Serializer for ChatSession model.
    """
    class Meta:
        model = ChatSession
        fields = ['id', 'user', 'messages', 'created_at', 'updated_at']
        read_only_fields = ['id', 'created_at', 'updated_at']
