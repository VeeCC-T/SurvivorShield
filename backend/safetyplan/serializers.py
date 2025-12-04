from rest_framework import serializers
from .models import SafetyPlan


class SafetyPlanSerializer(serializers.ModelSerializer):
    """
    Serializer for SafetyPlan model.
    
    Validates the JSON structure of safety plans to ensure required fields are present.
    """
    
    class Meta:
        model = SafetyPlan
        fields = ['id', 'json_content', 'created_at', 'updated_at']
        read_only_fields = ['id', 'created_at', 'updated_at']
    
    def validate_json_content(self, value):
        """
        Validate that json_content has the required structure.
        
        Required fields:
        - emergency_contacts: list of dicts with name, phone, relationship
        - safe_places: list of strings
        - warning_signs: list of strings
        - coping_strategies: list of strings
        - reasons_to_live: list of strings
        """
        if not isinstance(value, dict):
            raise serializers.ValidationError("json_content must be a JSON object")
        
        # Check required top-level fields
        required_fields = [
            'emergency_contacts',
            'safe_places',
            'warning_signs',
            'coping_strategies',
            'reasons_to_live'
        ]
        
        for field in required_fields:
            if field not in value:
                raise serializers.ValidationError(
                    f"Missing required field: {field}"
                )
        
        # Validate emergency_contacts structure
        emergency_contacts = value.get('emergency_contacts')
        if not isinstance(emergency_contacts, list):
            raise serializers.ValidationError(
                "emergency_contacts must be a list"
            )
        
        for contact in emergency_contacts:
            if not isinstance(contact, dict):
                raise serializers.ValidationError(
                    "Each emergency contact must be an object"
                )
            
            contact_required_fields = ['name', 'phone', 'relationship']
            for field in contact_required_fields:
                if field not in contact:
                    raise serializers.ValidationError(
                        f"Emergency contact missing required field: {field}"
                    )
        
        # Validate list fields
        list_fields = ['safe_places', 'warning_signs', 'coping_strategies', 'reasons_to_live']
        for field in list_fields:
            if not isinstance(value.get(field), list):
                raise serializers.ValidationError(
                    f"{field} must be a list"
                )
        
        return value
