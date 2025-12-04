"""
Tests for server-side encryption utilities.
"""

import os
import pytest
from unittest.mock import patch

from survivorshield.encryption import (
    encrypt_field,
    decrypt_field,
    get_encryption_key,
    generate_key,
    is_encryption_configured,
    EncryptionError,
    EncryptedTextField,
)


@pytest.fixture
def encryption_key():
    """Generate a test encryption key."""
    return generate_key()


@pytest.fixture
def set_encryption_key(encryption_key):
    """Set the ENCRYPTION_KEY environment variable for tests."""
    with patch.dict(os.environ, {'ENCRYPTION_KEY': encryption_key}):
        yield encryption_key


class TestEncryptionBasics:
    """Test basic encryption and decryption functionality."""
    
    def test_encrypt_decrypt_roundtrip(self, set_encryption_key):
        """Test that encrypting and decrypting returns the original value."""
        plaintext = "This is sensitive data"
        
        ciphertext = encrypt_field(plaintext)
        decrypted = decrypt_field(ciphertext)
        
        assert decrypted == plaintext
    
    def test_encrypt_produces_different_output(self, set_encryption_key):
        """Test that encryption produces different output each time (due to random nonce)."""
        plaintext = "Same data"
        
        ciphertext1 = encrypt_field(plaintext)
        ciphertext2 = encrypt_field(plaintext)
        
        # Ciphertexts should be different (different nonces)
        assert ciphertext1 != ciphertext2
        
        # But both should decrypt to the same plaintext
        assert decrypt_field(ciphertext1) == plaintext
        assert decrypt_field(ciphertext2) == plaintext
    
    def test_encrypt_empty_string(self, set_encryption_key):
        """Test that empty strings are handled correctly."""
        assert encrypt_field("") == ""
        assert decrypt_field("") == ""
    
    def test_encrypt_none(self, set_encryption_key):
        """Test that None values are handled correctly."""
        assert encrypt_field(None) is None
        assert decrypt_field(None) is None
    
    def test_encrypted_data_is_base64(self, set_encryption_key):
        """Test that encrypted data is valid base64."""
        import base64
        
        plaintext = "Test data"
        ciphertext = encrypt_field(plaintext)
        
        # Should be able to decode as base64
        try:
            base64.b64decode(ciphertext)
        except Exception:
            pytest.fail("Encrypted data is not valid base64")
    
    def test_encrypted_data_differs_from_plaintext(self, set_encryption_key):
        """Test that ciphertext doesn't contain plaintext."""
        plaintext = "Secret information"
        ciphertext = encrypt_field(plaintext)
        
        assert plaintext not in ciphertext


class TestEncryptionKeyManagement:
    """Test encryption key management."""
    
    def test_get_encryption_key_success(self, set_encryption_key):
        """Test that get_encryption_key returns valid key."""
        key = get_encryption_key()
        
        assert isinstance(key, bytes)
        assert len(key) == 32  # NaCl requires 32 bytes
    
    def test_get_encryption_key_missing(self):
        """Test that missing ENCRYPTION_KEY raises error."""
        with patch.dict(os.environ, {'ENCRYPTION_KEY': ''}, clear=True):
            with pytest.raises(EncryptionError, match="ENCRYPTION_KEY environment variable is not set"):
                get_encryption_key()
    
    def test_generate_key_format(self):
        """Test that generate_key produces valid key."""
        key = generate_key()
        
        # Should be a string
        assert isinstance(key, str)
        
        # Should be URL-safe base64
        import base64
        try:
            decoded = base64.urlsafe_b64decode(key + '==')
            # Should decode to 32 bytes
            assert len(decoded) == 32
        except Exception:
            pytest.fail("Generated key is not valid URL-safe base64")
    
    def test_is_encryption_configured_true(self, set_encryption_key):
        """Test that is_encryption_configured returns True when configured."""
        assert is_encryption_configured() is True
    
    def test_is_encryption_configured_false(self):
        """Test that is_encryption_configured returns False when not configured."""
        with patch.dict(os.environ, {'ENCRYPTION_KEY': ''}, clear=True):
            assert is_encryption_configured() is False


class TestEncryptionErrors:
    """Test error handling in encryption."""
    
    def test_decrypt_invalid_ciphertext(self, set_encryption_key):
        """Test that decrypting invalid data raises error."""
        with pytest.raises(EncryptionError, match="Decryption failed"):
            decrypt_field("invalid-base64-data!!!")
    
    def test_decrypt_with_wrong_key(self, encryption_key):
        """Test that decrypting with wrong key fails."""
        # Encrypt with one key
        with patch.dict(os.environ, {'ENCRYPTION_KEY': encryption_key}):
            ciphertext = encrypt_field("Secret data")
        
        # Try to decrypt with different key
        different_key = generate_key()
        with patch.dict(os.environ, {'ENCRYPTION_KEY': different_key}):
            with pytest.raises(EncryptionError, match="Decryption failed"):
                decrypt_field(ciphertext)


class TestEncryptedTextField:
    """Test the EncryptedTextField descriptor."""
    
    def test_encrypted_text_field_roundtrip(self, set_encryption_key):
        """Test that EncryptedTextField encrypts and decrypts transparently."""
        from django.db import models
        
        class TestModel:
            _encrypted_data = None
            data = EncryptedTextField('_encrypted_data')
        
        obj = TestModel()
        
        # Set plaintext
        obj.data = "Sensitive information"
        
        # Internal field should be encrypted
        assert obj._encrypted_data is not None
        assert obj._encrypted_data != "Sensitive information"
        
        # Getting should return plaintext
        assert obj.data == "Sensitive information"
    
    def test_encrypted_text_field_none(self, set_encryption_key):
        """Test that EncryptedTextField handles None values."""
        class TestModel:
            _encrypted_data = None
            data = EncryptedTextField('_encrypted_data')
        
        obj = TestModel()
        
        # Set None
        obj.data = None
        
        assert obj._encrypted_data is None
        assert obj.data is None


class TestUnicodeSupport:
    """Test that encryption supports Unicode characters."""
    
    def test_encrypt_unicode(self, set_encryption_key):
        """Test encryption of Unicode strings."""
        unicode_text = "Hello 世界 🌍 Привет"
        
        ciphertext = encrypt_field(unicode_text)
        decrypted = decrypt_field(ciphertext)
        
        assert decrypted == unicode_text
    
    def test_encrypt_emoji(self, set_encryption_key):
        """Test encryption of emoji."""
        emoji_text = "🔒 Encrypted 🔐 Data 🛡️"
        
        ciphertext = encrypt_field(emoji_text)
        decrypted = decrypt_field(ciphertext)
        
        assert decrypted == emoji_text


# Property-Based Tests
from hypothesis import given, strategies as st, settings, HealthCheck
from contextlib import contextmanager


@contextmanager
def temp_encryption_key():
    """Context manager to temporarily set an encryption key for testing."""
    key = generate_key()
    with patch.dict(os.environ, {'ENCRYPTION_KEY': key}):
        yield key


class TestEncryptionProperties:
    """Property-based tests for encryption utilities."""
    
    @given(plaintext=st.text(min_size=1, max_size=1000))
    @settings(
        max_examples=100,
        suppress_health_check=[HealthCheck.function_scoped_fixture]
    )
    def test_property_25_server_side_encryption_uses_environment_keys(self, plaintext):
        """
        **Feature: survivor-shield-backend, Property 25: Server-side encryption uses environment keys**
        
        For any field configured for server-side encryption, the encrypted value stored 
        in the database should not match the plaintext, and decryption should use keys 
        from environment variables.
        
        **Validates: Requirements 8.4**
        """
        with temp_encryption_key():
            # Encrypt the plaintext
            ciphertext = encrypt_field(plaintext)
            
            # Property 1: Encrypted value should not match plaintext
            assert ciphertext != plaintext, "Ciphertext should not match plaintext"
            
            # Property 2: Ciphertext should be base64 encoded (not plaintext)
            # For longer plaintexts, check that the plaintext is not obviously visible
            if len(plaintext) > 10:
                # For longer strings, the plaintext should not appear as-is
                assert plaintext not in ciphertext, "Long plaintext should not be visible in ciphertext"
            
            # Property 3: Decryption should use environment key and return original plaintext
            decrypted = decrypt_field(ciphertext)
            assert decrypted == plaintext, "Decryption should return original plaintext"
            
            # Property 4: Encryption should use the key from environment variable
            # (This is implicitly tested by the fact that get_encryption_key() is called)
            # If ENCRYPTION_KEY is not set, get_encryption_key() would raise EncryptionError
            assert is_encryption_configured(), "Encryption should be configured via environment"
            
            # Property 5: Ciphertext should be valid base64
            import base64
            try:
                base64.b64decode(ciphertext)
            except Exception:
                pytest.fail("Ciphertext should be valid base64")
    
    @given(plaintext=st.text(min_size=1, max_size=1000))
    @settings(
        max_examples=100,
        suppress_health_check=[HealthCheck.function_scoped_fixture]
    )
    def test_encryption_produces_unique_ciphertexts(self, plaintext):
        """
        For any plaintext, encrypting it multiple times should produce different 
        ciphertexts (due to random nonces), but all should decrypt to the same plaintext.
        """
        with temp_encryption_key():
            # Encrypt the same plaintext multiple times
            ciphertext1 = encrypt_field(plaintext)
            ciphertext2 = encrypt_field(plaintext)
            ciphertext3 = encrypt_field(plaintext)
            
            # All ciphertexts should be different (random nonces)
            assert ciphertext1 != ciphertext2, "Ciphertexts should differ due to random nonces"
            assert ciphertext2 != ciphertext3, "Ciphertexts should differ due to random nonces"
            assert ciphertext1 != ciphertext3, "Ciphertexts should differ due to random nonces"
            
            # But all should decrypt to the same plaintext
            assert decrypt_field(ciphertext1) == plaintext
            assert decrypt_field(ciphertext2) == plaintext
            assert decrypt_field(ciphertext3) == plaintext
    
    @given(plaintext=st.text(min_size=0, max_size=1000))
    @settings(
        max_examples=100,
        suppress_health_check=[HealthCheck.function_scoped_fixture]
    )
    def test_encryption_roundtrip_property(self, plaintext):
        """
        For any text (including empty strings), encrypting then decrypting 
        should return the original value.
        """
        with temp_encryption_key():
            if plaintext == "":
                # Empty strings are passed through unchanged
                assert encrypt_field(plaintext) == plaintext
                assert decrypt_field(plaintext) == plaintext
            else:
                ciphertext = encrypt_field(plaintext)
                decrypted = decrypt_field(ciphertext)
                assert decrypted == plaintext, "Round-trip should preserve data"
    
    @given(
        plaintext=st.text(
            min_size=1, 
            max_size=1000,
            alphabet=st.characters(
                blacklist_categories=('Cs',),  # Exclude surrogates
                blacklist_characters=('\x00',)  # Exclude null bytes
            )
        )
    )
    @settings(
        max_examples=100,
        suppress_health_check=[HealthCheck.function_scoped_fixture]
    )
    def test_encryption_preserves_all_characters(self, plaintext):
        """
        For any text with various Unicode characters, encryption should preserve 
        all characters exactly.
        """
        with temp_encryption_key():
            ciphertext = encrypt_field(plaintext)
            decrypted = decrypt_field(ciphertext)
            
            # Check that every character is preserved
            assert len(decrypted) == len(plaintext), "Length should be preserved"
            assert decrypted == plaintext, "All characters should be preserved"
    
    @given(plaintext=st.text(min_size=1, max_size=100))
    @settings(
        max_examples=50,
        suppress_health_check=[HealthCheck.function_scoped_fixture]
    )
    def test_encryption_with_different_keys_produces_different_results(self, plaintext):
        """
        For any plaintext, encrypting with different keys should produce 
        ciphertexts that cannot be decrypted with the wrong key.
        """
        # Generate two different keys
        key1 = generate_key()
        key2 = generate_key()
        
        # Encrypt with first key
        with patch.dict(os.environ, {'ENCRYPTION_KEY': key1}):
            ciphertext1 = encrypt_field(plaintext)
        
        # Encrypt with second key
        with patch.dict(os.environ, {'ENCRYPTION_KEY': key2}):
            ciphertext2 = encrypt_field(plaintext)
        
        # Ciphertexts should be different
        assert ciphertext1 != ciphertext2, "Different keys should produce different ciphertexts"
        
        # Decrypting with wrong key should fail
        with patch.dict(os.environ, {'ENCRYPTION_KEY': key2}):
            with pytest.raises(EncryptionError):
                decrypt_field(ciphertext1)
        
        # Decrypting with correct key should work
        with patch.dict(os.environ, {'ENCRYPTION_KEY': key1}):
            decrypted = decrypt_field(ciphertext1)
            assert decrypted == plaintext
