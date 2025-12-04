"""
Tests for file upload validation.
"""
import pytest
from io import BytesIO
from django.core.files.uploadedfile import SimpleUploadedFile
from reports.validators import validate_file_size, validate_file_mime_type, validate_file, MAX_FILE_SIZE, ALLOWED_MIME_TYPES
from django.core.exceptions import ValidationError
from hypothesis import given, strategies as st, settings
import string


class TestFileValidation:
    """Test file upload validators."""
    
    def test_file_size_within_limit(self):
        """Test that files within size limit pass validation."""
        # Create a 1MB file
        file_content = b'x' * (1 * 1024 * 1024)
        file = SimpleUploadedFile("test.pdf", file_content, content_type="application/pdf")
        
        # Should not raise exception
        validate_file_size(file)
    
    def test_file_size_exceeds_limit(self):
        """Test that files exceeding size limit fail validation."""
        # Create an 11MB file (exceeds 10MB limit)
        file_content = b'x' * (11 * 1024 * 1024)
        file = SimpleUploadedFile("test.pdf", file_content, content_type="application/pdf")
        
        with pytest.raises(ValidationError) as exc_info:
            validate_file_size(file)
        
        assert "exceeds maximum allowed size" in str(exc_info.value)
    
    def test_allowed_mime_type_image(self):
        """Test that image MIME types are allowed."""
        file = SimpleUploadedFile("test.jpg", b"content", content_type="image/jpeg")
        validate_file_mime_type(file)
    
    def test_allowed_mime_type_pdf(self):
        """Test that PDF MIME type is allowed."""
        file = SimpleUploadedFile("test.pdf", b"content", content_type="application/pdf")
        validate_file_mime_type(file)
    
    def test_allowed_mime_type_word(self):
        """Test that Word document MIME types are allowed."""
        file = SimpleUploadedFile(
            "test.docx",
            b"content",
            content_type="application/vnd.openxmlformats-officedocument.wordprocessingml.document"
        )
        validate_file_mime_type(file)
    
    def test_disallowed_mime_type(self):
        """Test that disallowed MIME types fail validation."""
        file = SimpleUploadedFile("test.exe", b"content", content_type="application/x-msdownload")
        
        with pytest.raises(ValidationError) as exc_info:
            validate_file_mime_type(file)
        
        assert "not allowed" in str(exc_info.value)
    
    def test_validate_file_combines_checks(self):
        """Test that validate_file runs all validations."""
        # Valid file
        file = SimpleUploadedFile("test.pdf", b"content", content_type="application/pdf")
        validate_file(file)
        
        # Invalid MIME type
        file = SimpleUploadedFile("test.exe", b"content", content_type="application/x-msdownload")
        with pytest.raises(ValidationError):
            validate_file(file)
        
        # Invalid size
        file_content = b'x' * (11 * 1024 * 1024)
        file = SimpleUploadedFile("test.pdf", file_content, content_type="application/pdf")
        with pytest.raises(ValidationError):
            validate_file(file)


# Custom strategies for generating test data
@st.composite
def valid_file_size(draw):
    """Generate valid file sizes (0 to MAX_FILE_SIZE bytes)."""
    return draw(st.integers(min_value=0, max_value=MAX_FILE_SIZE))


@st.composite
def invalid_file_size(draw):
    """Generate invalid file sizes (exceeding MAX_FILE_SIZE)."""
    return draw(st.integers(min_value=MAX_FILE_SIZE + 1, max_value=MAX_FILE_SIZE + 10 * 1024 * 1024))


@st.composite
def valid_mime_type(draw):
    """Generate valid MIME types from the allowed list."""
    return draw(st.sampled_from(ALLOWED_MIME_TYPES))


@st.composite
def invalid_mime_type(draw):
    """Generate invalid MIME types not in the allowed list."""
    # Common invalid MIME types
    invalid_types = [
        'application/x-msdownload',  # .exe
        'application/x-executable',
        'application/x-sh',  # shell scripts
        'application/x-python',
        'text/javascript',
        'application/javascript',
        'video/mp4',
        'audio/mpeg',
        'application/zip',
        'application/x-rar-compressed',
        'application/octet-stream',
    ]
    return draw(st.sampled_from(invalid_types))


@st.composite
def filename_with_extension(draw):
    """Generate valid filenames with extensions."""
    name = draw(st.text(
        alphabet=string.ascii_letters + string.digits + '_-',
        min_size=1,
        max_size=20
    ))
    extension = draw(st.sampled_from(['jpg', 'pdf', 'docx', 'txt', 'png', 'xlsx']))
    return f"{name}.{extension}"


@pytest.mark.django_db(transaction=True)
@pytest.mark.property
class TestFileValidationProperties:
    """Property-based tests for file upload validation."""
    
    # **Feature: survivor-shield-backend, Property 12: File size validation**
    @settings(deadline=None, max_examples=100)
    @given(
        file_size=valid_file_size(),
        filename=filename_with_extension(),
        mime_type=valid_mime_type()
    )
    def test_file_size_validation_accepts_valid_sizes(self, file_size, filename, mime_type):
        """
        For any file attachment with size <= 10MB, the upload should be accepted.
        
        Validates: Requirements 4.4
        """
        # Create a file with the specified size
        file_content = b'x' * file_size
        file = SimpleUploadedFile(filename, file_content, content_type=mime_type)
        
        # Should not raise ValidationError
        try:
            validate_file_size(file)
        except ValidationError as e:
            pytest.fail(f"Valid file size {file_size} bytes should be accepted: {e}")
    
    # **Feature: survivor-shield-backend, Property 12: File size validation**
    @settings(deadline=None, max_examples=100)
    @given(
        file_size=invalid_file_size(),
        filename=filename_with_extension(),
        mime_type=valid_mime_type()
    )
    def test_file_size_validation_rejects_oversized_files(self, file_size, filename, mime_type):
        """
        For any file attachment exceeding 10MB, the upload should be rejected with validation errors.
        
        Validates: Requirements 4.4
        """
        # Create a file with the specified size (exceeding limit)
        file_content = b'x' * file_size
        file = SimpleUploadedFile(filename, file_content, content_type=mime_type)
        
        # Should raise ValidationError
        with pytest.raises(ValidationError) as exc_info:
            validate_file_size(file)
        
        # Error message should mention size limit
        error_message = str(exc_info.value)
        assert "exceeds maximum allowed size" in error_message or "size" in error_message.lower(), \
            f"Error message should mention size limit: {error_message}"
    
    # **Feature: survivor-shield-backend, Property 13: MIME type validation**
    @settings(deadline=None, max_examples=100)
    @given(
        mime_type=valid_mime_type(),
        filename=filename_with_extension(),
        file_size=st.integers(min_value=1, max_value=1024)  # Small files for speed
    )
    def test_mime_type_validation_accepts_allowed_types(self, mime_type, filename, file_size):
        """
        For any file attachment with a MIME type in the allowed list (image/*, application/pdf,
        application/msword, application/vnd.openxmlformats-officedocument.*), the upload
        should be accepted.
        
        Validates: Requirements 4.5
        """
        # Create a file with the specified MIME type
        file_content = b'x' * file_size
        file = SimpleUploadedFile(filename, file_content, content_type=mime_type)
        
        # Should not raise ValidationError
        try:
            validate_file_mime_type(file)
        except ValidationError as e:
            pytest.fail(f"Valid MIME type {mime_type} should be accepted: {e}")
    
    # **Feature: survivor-shield-backend, Property 13: MIME type validation**
    @settings(deadline=None, max_examples=100)
    @given(
        mime_type=invalid_mime_type(),
        filename=filename_with_extension(),
        file_size=st.integers(min_value=1, max_value=1024)  # Small files for speed
    )
    def test_mime_type_validation_rejects_disallowed_types(self, mime_type, filename, file_size):
        """
        For any file attachment with a MIME type not in the allowed list (image/*,
        application/pdf, application/msword, application/vnd.openxmlformats-officedocument.*),
        the upload should be rejected with validation errors.
        
        Validates: Requirements 4.5
        """
        # Create a file with the specified MIME type (not in allowed list)
        file_content = b'x' * file_size
        file = SimpleUploadedFile(filename, file_content, content_type=mime_type)
        
        # Should raise ValidationError
        with pytest.raises(ValidationError) as exc_info:
            validate_file_mime_type(file)
        
        # Error message should mention MIME type or file type
        error_message = str(exc_info.value)
        assert "not allowed" in error_message.lower() or "type" in error_message.lower(), \
            f"Error message should mention file type restriction: {error_message}"
