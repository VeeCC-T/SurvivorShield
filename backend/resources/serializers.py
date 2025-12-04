"""
Serializers for Resource model and related operations.
"""
import re
from rest_framework import serializers
from .models import Resource


class ResourceSerializer(serializers.ModelSerializer):
    """
    Serializer for Resource model.
    
    Handles validation of required fields, lat/lng ranges, and phone format.
    """
    # Read-only fields
    id = serializers.UUIDField(read_only=True)
    created_at = serializers.DateTimeField(read_only=True)
    
    # Optional distance field for geo-filtered results
    distance = serializers.FloatField(read_only=True, required=False)
    
    class Meta:
        model = Resource
        fields = [
            'id',
            'name',
            'category',
            'address',
            'lat',
            'lng',
            'phone',
            'website',
            'languages',
            'created_at',
            'distance',  # Only present in geo-filtered results
        ]
        read_only_fields = ['id', 'created_at']
    
    def validate_name(self, value):
        """Validate that name is not empty."""
        if not value or not value.strip():
            raise serializers.ValidationError("Name cannot be empty.")
        return value.strip()
    
    def validate_category(self, value):
        """Validate that category is not empty."""
        if not value or not value.strip():
            raise serializers.ValidationError("Category cannot be empty.")
        return value.strip()
    
    def validate_address(self, value):
        """Validate that address is not empty."""
        if not value or not value.strip():
            raise serializers.ValidationError("Address cannot be empty.")
        return value.strip()
    
    def validate_phone(self, value):
        """
        Validate phone format.
        
        Accepts various phone formats including:
        - (123) 456-7890
        - 123-456-7890
        - 123.456.7890
        - 1234567890
        - +1 123 456 7890
        """
        if not value or not value.strip():
            raise serializers.ValidationError("Phone cannot be empty.")
        
        # Remove common separators and spaces
        cleaned = re.sub(r'[\s\-\.\(\)]', '', value)
        
        # Check if it contains only digits and optional leading +
        if not re.match(r'^\+?\d{7,15}$', cleaned):
            raise serializers.ValidationError(
                "Phone must contain 7-15 digits and may include +, -, ., (), or spaces."
            )
        
        return value.strip()
    
    def validate_lat(self, value):
        """
        Validate latitude range.
        
        Latitude must be between -90 and 90 degrees.
        """
        if value is not None:
            if value < -90 or value > 90:
                raise serializers.ValidationError(
                    "Latitude must be between -90 and 90 degrees."
                )
        return value
    
    def validate_lng(self, value):
        """
        Validate longitude range.
        
        Longitude must be between -180 and 180 degrees.
        """
        if value is not None:
            if value < -180 or value > 180:
                raise serializers.ValidationError(
                    "Longitude must be between -180 and 180 degrees."
                )
        return value
    
    def validate(self, data):
        """
        Validate that lat and lng are both provided or both null.
        """
        lat = data.get('lat')
        lng = data.get('lng')
        
        # If one is provided, both must be provided
        if (lat is not None and lng is None) or (lat is None and lng is not None):
            raise serializers.ValidationError(
                "Both latitude and longitude must be provided together, or both must be null."
            )
        
        return data
