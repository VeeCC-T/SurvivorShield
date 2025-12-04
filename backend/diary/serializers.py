import base64
from rest_framework import serializers
from .models import DiaryEntry


class DiaryEntrySerializer(serializers.ModelSerializer):
    """
    Serializer for DiaryEntry model.
    
    Validates that ciphertext is not empty and is properly base64-encoded.
    The user field is automatically set from the request context.
    """
    
    class Meta:
        model = DiaryEntry
        fields = ['id', 'ciphertext', 'metadata', 'created_at']
        read_only_fields = ['id', 'created_at']
    
    def validate_ciphertext(self, value):
        """
        Validate that ciphertext is not empty and is base64-encoded.
        """
        if not value or not value.strip():
            raise serializers.ValidationError("Ciphertext cannot be empty")
        
        # Validate base64 encoding
        try:
            # Try to decode to verify it's valid base64
            base64.b64decode(value, validate=True)
        except Exception:
            raise serializers.ValidationError(
                "Ciphertext must be valid base64-encoded data"
            )
        
        return value
    
    def create(self, validated_data):
        """
        Create a new diary entry with the authenticated user.
        """
        # Get user from request context
        user = self.context['request'].user
        validated_data['user'] = user
        return super().create(validated_data)
