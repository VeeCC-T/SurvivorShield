"""
Secure file storage utilities for Report attachments.
"""
import os
import uuid
from datetime import datetime
from django.conf import settings
from django.core.files.storage import default_storage


def get_report_upload_path(filename):
    """
    Generate a secure upload path for report attachments.
    
    Files are stored with UUID-based names to prevent path traversal attacks
    and organized by year/month for better file management.
    
    Args:
        filename: Original filename
        
    Returns:
        str: Secure file path in format: reports/YYYY/MM/uuid.ext
    """
    # Get file extension
    ext = os.path.splitext(filename)[1].lower()
    
    # Generate UUID-based filename
    unique_filename = f"{uuid.uuid4()}{ext}"
    
    # Organize by year and month
    now = datetime.now()
    year = now.strftime('%Y')
    month = now.strftime('%m')
    
    # Return path: reports/YYYY/MM/uuid.ext
    return os.path.join('reports', year, month, unique_filename)


def save_report_file(uploaded_file):
    """
    Save an uploaded file to secure storage.
    
    Args:
        uploaded_file: Django UploadedFile object
        
    Returns:
        str: Relative path to the saved file
    """
    # Generate secure path
    file_path = get_report_upload_path(uploaded_file.name)
    
    # Save file using Django's storage backend
    saved_path = default_storage.save(file_path, uploaded_file)
    
    return saved_path


def delete_report_file(file_path):
    """
    Delete a file from storage.
    
    Args:
        file_path: Relative path to the file
        
    Returns:
        bool: True if file was deleted, False otherwise
    """
    try:
        if default_storage.exists(file_path):
            default_storage.delete(file_path)
            return True
    except Exception:
        # Log error in production
        pass
    return False
