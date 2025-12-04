"""
File upload validators for Report attachments.
"""
from django.core.exceptions import ValidationError


# Maximum file size: 10MB
MAX_FILE_SIZE = 10 * 1024 * 1024  # 10MB in bytes

# Allowed MIME types for file uploads
ALLOWED_MIME_TYPES = [
    # Images
    'image/jpeg',
    'image/jpg',
    'image/png',
    'image/gif',
    'image/bmp',
    'image/webp',
    'image/svg+xml',
    # PDFs
    'application/pdf',
    # Microsoft Word
    'application/msword',
    'application/vnd.openxmlformats-officedocument.wordprocessingml.document',
    # Microsoft Excel
    'application/vnd.ms-excel',
    'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
    # Microsoft PowerPoint
    'application/vnd.ms-powerpoint',
    'application/vnd.openxmlformats-officedocument.presentationml.presentation',
    # Text files
    'text/plain',
]


def validate_file_size(file):
    """
    Validate that the uploaded file does not exceed the maximum size.
    
    Args:
        file: UploadedFile object
        
    Raises:
        ValidationError: If file size exceeds MAX_FILE_SIZE
    """
    if file.size > MAX_FILE_SIZE:
        max_size_mb = MAX_FILE_SIZE / (1024 * 1024)
        raise ValidationError(
            f'File size exceeds maximum allowed size of {max_size_mb}MB. '
            f'Your file is {file.size / (1024 * 1024):.2f}MB.'
        )


def validate_file_mime_type(file):
    """
    Validate that the uploaded file has an allowed MIME type.
    
    Args:
        file: UploadedFile object
        
    Raises:
        ValidationError: If file MIME type is not in ALLOWED_MIME_TYPES
    """
    if file.content_type not in ALLOWED_MIME_TYPES:
        raise ValidationError(
            f'File type "{file.content_type}" is not allowed. '
            f'Allowed types: images, PDFs, and Microsoft Office documents.'
        )


def validate_file(file):
    """
    Run all file validations.
    
    Args:
        file: UploadedFile object
        
    Raises:
        ValidationError: If any validation fails
    """
    validate_file_size(file)
    validate_file_mime_type(file)
