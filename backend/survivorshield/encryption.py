"""
Server-side encryption utilities using PyNaCl (libsodium).

This module provides field-level encryption for sensitive data that needs to be
stored encrypted at rest but searchable or processable by the server.

For maximum privacy (like diary entries), use client-side encryption instead.
"""

import os
import base64
from functools import wraps
from typing import Optional

import nacl.secret
import nacl.utils
from django.conf import settings


class EncryptionError(Exception):
    """Raised when encryption or decryption fails."""
    pass


def get_encryption_key() -> bytes:
    """
    Get the encryption key from environment variables.
    
    Returns:
        bytes: The encryption key (32 bytes for NaCl SecretBox)
        
    Raises:
        EncryptionError: If ENCRYPTION_KEY is not set or invalid
    """
    key_str = os.environ.get('ENCRYPTION_KEY', '')
    
    if not key_str:
        raise EncryptionError(
            "ENCRYPTION_KEY environment variable is not set. "
            "Generate one with: python -c \"import secrets; print(secrets.token_urlsafe(32))\""
        )
    
    try:
        # Decode the URL-safe base64 key
        key_bytes = base64.urlsafe_b64decode(key_str + '==')  # Add padding if needed
        
        # NaCl SecretBox requires exactly 32 bytes
        if len(key_bytes) != 32:
            raise EncryptionError(f"Encryption key must be 32 bytes, got {len(key_bytes)}")
        
        return key_bytes
    except Exception as e:
        raise EncryptionError(f"Invalid ENCRYPTION_KEY format: {e}")


def encrypt_field(plaintext: str) -> str:
    """
    Encrypt a string field using NaCl SecretBox (XSalsa20-Poly1305).
    
    Args:
        plaintext: The string to encrypt
        
    Returns:
        str: Base64-encoded ciphertext (includes nonce)
        
    Raises:
        EncryptionError: If encryption fails
    """
    if not plaintext:
        return plaintext
    
    try:
        key = get_encryption_key()
        box = nacl.secret.SecretBox(key)
        
        # Encrypt (automatically generates and prepends nonce)
        encrypted = box.encrypt(plaintext.encode('utf-8'))
        
        # Return as base64 string for storage
        return base64.b64encode(encrypted).decode('ascii')
    except Exception as e:
        raise EncryptionError(f"Encryption failed: {e}")


def decrypt_field(ciphertext: str) -> str:
    """
    Decrypt a string field encrypted with encrypt_field.
    
    Args:
        ciphertext: Base64-encoded ciphertext (includes nonce)
        
    Returns:
        str: The decrypted plaintext
        
    Raises:
        EncryptionError: If decryption fails
    """
    if not ciphertext:
        return ciphertext
    
    try:
        key = get_encryption_key()
        box = nacl.secret.SecretBox(key)
        
        # Decode from base64
        encrypted = base64.b64decode(ciphertext)
        
        # Decrypt (nonce is prepended to ciphertext)
        decrypted = box.decrypt(encrypted)
        
        return decrypted.decode('utf-8')
    except Exception as e:
        raise EncryptionError(f"Decryption failed: {e}")


def encrypted_field(field_name: str):
    """
    Decorator for model methods to automatically encrypt/decrypt a field.
    
    Usage:
        class MyModel(models.Model):
            _encrypted_data = models.TextField()
            
            @property
            @encrypted_field('_encrypted_data')
            def data(self):
                return self._encrypted_data
            
            @data.setter
            @encrypted_field('_encrypted_data')
            def data(self, value):
                self._encrypted_data = value
    
    Args:
        field_name: The name of the field to encrypt/decrypt
    """
    def decorator(func):
        @wraps(func)
        def wrapper(self, *args, **kwargs):
            # Check if this is a getter or setter
            if args:  # Setter
                value = args[0]
                if value is not None:
                    encrypted_value = encrypt_field(value)
                    setattr(self, field_name, encrypted_value)
                else:
                    setattr(self, field_name, None)
                return func(self, *args, **kwargs)
            else:  # Getter
                encrypted_value = getattr(self, field_name, None)
                if encrypted_value:
                    return decrypt_field(encrypted_value)
                return None
        return wrapper
    return decorator


class EncryptedTextField:
    """
    A descriptor for transparent field-level encryption in Django models.
    
    Usage:
        class MyModel(models.Model):
            _encrypted_data = models.TextField()
            data = EncryptedTextField('_encrypted_data')
    """
    
    def __init__(self, field_name: str):
        self.field_name = field_name
    
    def __get__(self, instance, owner):
        if instance is None:
            return self
        
        encrypted_value = getattr(instance, self.field_name, None)
        if encrypted_value:
            return decrypt_field(encrypted_value)
        return None
    
    def __set__(self, instance, value):
        if value is not None:
            encrypted_value = encrypt_field(value)
            setattr(instance, self.field_name, encrypted_value)
        else:
            setattr(instance, self.field_name, None)


# Convenience functions for testing
def generate_key() -> str:
    """
    Generate a new encryption key suitable for ENCRYPTION_KEY environment variable.
    
    Returns:
        str: URL-safe base64-encoded 32-byte key
    """
    import secrets
    return secrets.token_urlsafe(32)


def is_encryption_configured() -> bool:
    """
    Check if encryption is properly configured.
    
    Returns:
        bool: True if ENCRYPTION_KEY is set and valid
    """
    try:
        get_encryption_key()
        return True
    except EncryptionError:
        return False
