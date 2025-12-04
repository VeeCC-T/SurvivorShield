"""
Serializers for Report model and related operations.
"""
from rest_framework import serializers
from .models import Report
from .validators import validate_file
from .storage import save_report_file


class ReportSerializer(serializers.ModelSerializer):
    """
    Serializer for Report model.
    
    Handles validation of required fields (title, description),
    optional fields (location, attachments), and file uploads.
    """
    # Accept multiple file uploads
    files = serializers.ListField(
        child=serializers.FileField(),
        write_only=True,
        required=False,
        allow_empty=True,
        help_text="List of files to attach to the report (max 10MB each)"
    )
    
    # Read-only fields
    id = serializers.UUIDField(read_only=True)
    timestamp = serializers.DateTimeField(read_only=True)
    created_at = serializers.DateTimeField(read_only=True)
    user = serializers.PrimaryKeyRelatedField(read_only=True)
    reviewed_by = serializers.PrimaryKeyRelatedField(read_only=True)
    
    class Meta:
        model = Report
        fields = [
            'id',
            'user',
            'title',
            'description',
            'attachments',
            'location',
            'timestamp',
            'tags',
            'reviewed_by',
            'created_at',
            'files',  # Write-only field for file uploads
        ]
        read_only_fields = ['id', 'timestamp', 'created_at', 'user', 'reviewed_by', 'attachments']
    
    def validate_title(self, value):
        """Validate that title is not empty."""
        if not value or not value.strip():
            raise serializers.ValidationError("Title cannot be empty.")
        return value.strip()
    
    def validate_description(self, value):
        """Validate that description is not empty."""
        if not value or not value.strip():
            raise serializers.ValidationError("Description cannot be empty.")
        return value.strip()
    
    def validate_files(self, files):
        """
        Validate uploaded files.
        
        Checks file size and MIME type for each uploaded file.
        """
        if not files:
            return []
        
        for file in files:
            validate_file(file)
        
        return files
    
    def create(self, validated_data):
        """
        Create a new Report instance.
        
        Handles file uploads and stores file paths in attachments field.
        Associates the report with the authenticated user if available.
        """
        # Extract files from validated data
        files = validated_data.pop('files', [])
        
        # Get the authenticated user from the request context
        request = self.context.get('request')
        if request and request.user.is_authenticated:
            validated_data['user'] = request.user
        
        # Create the report instance
        report = Report.objects.create(**validated_data)
        
        # Handle file uploads
        if files:
            file_paths = []
            for file in files:
                try:
                    file_path = save_report_file(file)
                    file_paths.append(file_path)
                except Exception as e:
                    # If file upload fails, we should still create the report
                    # but log the error
                    pass
            
            # Update attachments field with file paths
            report.attachments = file_paths
            report.save()
        
        return report
    
    def to_representation(self, instance):
        """
        Customize the output representation.
        
        Converts user and reviewed_by to email strings for better readability.
        """
        representation = super().to_representation(instance)
        
        # Convert user UUID to email if available
        if instance.user:
            representation['user'] = instance.user.email
        
        # Convert reviewed_by UUID to email if available
        if instance.reviewed_by:
            representation['reviewed_by'] = instance.reviewed_by.email
        
        return representation
