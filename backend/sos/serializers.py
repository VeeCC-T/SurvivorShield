from rest_framework import serializers
from .models import SOSLog


class SOSSerializer(serializers.ModelSerializer):
    """
    Serializer for SOS alert requests.
    
    Validates contact preferences structure and location format.
    """
    
    class Meta:
        model = SOSLog
        fields = ['id', 'contact_preferences', 'location', 'timestamp']
        read_only_fields = ['id', 'timestamp']
    
    def validate_contact_preferences(self, value):
        """
        Validate that contact_preferences has the expected structure.
        
        Expected format:
        {
            "call_emergency": bool,
            "notify_contacts": [list of contact IDs],
            "share_location": bool
        }
        """
        if not isinstance(value, dict):
            raise serializers.ValidationError(
                "contact_preferences must be a JSON object"
            )
        
        # Validate required fields
        required_fields = ['call_emergency', 'notify_contacts', 'share_location']
        for field in required_fields:
            if field not in value:
                raise serializers.ValidationError(
                    f"contact_preferences must include '{field}' field"
                )
        
        # Validate field types
        if not isinstance(value['call_emergency'], bool):
            raise serializers.ValidationError(
                "call_emergency must be a boolean"
            )
        
        if not isinstance(value['notify_contacts'], list):
            raise serializers.ValidationError(
                "notify_contacts must be a list"
            )
        
        if not isinstance(value['share_location'], bool):
            raise serializers.ValidationError(
                "share_location must be a boolean"
            )
        
        return value
    
    def validate_location(self, value):
        """
        Validate that location has the expected format with lat and lng.
        
        Expected format:
        {
            "lat": float,
            "lng": float
        }
        """
        if not isinstance(value, dict):
            raise serializers.ValidationError(
                "location must be a JSON object"
            )
        
        # Validate required fields
        if 'lat' not in value or 'lng' not in value:
            raise serializers.ValidationError(
                "location must include 'lat' and 'lng' fields"
            )
        
        # Validate latitude range
        try:
            lat = float(value['lat'])
            if lat < -90 or lat > 90:
                raise serializers.ValidationError(
                    "latitude must be between -90 and 90"
                )
        except (ValueError, TypeError):
            raise serializers.ValidationError(
                "latitude must be a valid number"
            )
        
        # Validate longitude range
        try:
            lng = float(value['lng'])
            if lng < -180 or lng > 180:
                raise serializers.ValidationError(
                    "longitude must be between -180 and 180"
                )
        except (ValueError, TypeError):
            raise serializers.ValidationError(
                "longitude must be a valid number"
            )
        
        return value
