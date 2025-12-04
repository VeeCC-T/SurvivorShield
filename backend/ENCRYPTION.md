# Encryption Guide for SurvivorShield

This document provides detailed information about encryption in SurvivorShield, including implementation details, usage examples, and security considerations.

## Overview

SurvivorShield supports two encryption approaches:

1. **Client-Side Encryption**: Data encrypted in the browser before transmission (recommended for diary entries)
2. **Server-Side Encryption**: Data encrypted on the server using field-level encryption (for searchable data)

## Client-Side Encryption

### Algorithm Details

- **Encryption Algorithm**: AES-GCM (Advanced Encryption Standard - Galois/Counter Mode)
- **Key Size**: 256 bits
- **Key Derivation Function**: PBKDF2 (Password-Based Key Derivation Function 2)
- **Hash Function**: SHA-256
- **Iterations**: 100,000 (configurable based on performance requirements)
- **IV (Initialization Vector)**: 12 bytes, randomly generated for each encryption
- **Authentication**: Built-in with GCM mode (provides both confidentiality and authenticity)

### Why AES-GCM?

- **Authenticated Encryption**: Provides both confidentiality and integrity
- **Performance**: Hardware-accelerated on modern CPUs
- **Security**: NIST-approved, widely vetted
- **Browser Support**: Native support via Web Crypto API

### Implementation

The client-side encryption uses the Web Crypto API, which is available in all modern browsers:

```javascript
// See README.md for full implementation
async function encryptDiaryEntry(plaintext, password) {
  // 1. Derive encryption key from password using PBKDF2
  // 2. Generate random IV
  // 3. Encrypt using AES-GCM
  // 4. Combine IV + ciphertext and encode as base64
}
```

### Security Considerations

#### Salt Management

The example code uses a static salt (`'survivor-shield-salt'`). In production, you should:

1. **Use per-user salts**: Derive salt from user ID or email
2. **Store salt with user**: Save salt in user profile
3. **Never reuse salts**: Each user should have a unique salt

Example:
```javascript
const salt = encoder.encode(`survivor-shield-${userId}`);
```

#### Password Requirements

Since encryption security depends on password strength:

- Minimum 12 characters recommended
- Mix of uppercase, lowercase, numbers, symbols
- Use password strength meter in UI
- Consider passphrase approach (e.g., "correct-horse-battery-staple")

#### Key Derivation Iterations

The number of PBKDF2 iterations affects both security and performance:

- **100,000 iterations**: Good balance for most devices (recommended)
- **250,000 iterations**: Higher security, slower on mobile devices
- **500,000+ iterations**: Maximum security, may be too slow for some users

Adjust based on your threat model and user base.

### Data Flow

```
User Input → Encrypt in Browser → Send Ciphertext → Store in Database
                                                            ↓
User Request ← Decrypt in Browser ← Receive Ciphertext ← Retrieve from Database
```

The server never sees plaintext data.

## Server-Side Encryption

### Algorithm Details

- **Encryption Algorithm**: XSalsa20-Poly1305 (via NaCl SecretBox)
- **Key Size**: 256 bits (32 bytes)
- **Nonce**: 24 bytes, randomly generated for each encryption
- **Authentication**: Built-in with Poly1305 MAC
- **Library**: PyNaCl (Python binding for libsodium)

### Why XSalsa20-Poly1305?

- **Authenticated Encryption**: Provides both confidentiality and integrity
- **Performance**: Very fast, even without hardware acceleration
- **Security**: Designed by Daniel J. Bernstein, extensively analyzed
- **Simplicity**: Hard to misuse, automatic nonce handling

### Implementation

The backend provides utilities in `survivorshield/encryption.py`:

```python
from survivorshield.encryption import encrypt_field, decrypt_field

# Basic usage
ciphertext = encrypt_field("sensitive data")
plaintext = decrypt_field(ciphertext)

# In Django models
from survivorshield.encryption import EncryptedTextField

class MyModel(models.Model):
    _encrypted_field = models.TextField()
    field = EncryptedTextField('_encrypted_field')
```

### Key Management

#### Generating Keys

Generate a secure encryption key:

```bash
python -c "import secrets; print(secrets.token_urlsafe(32))"
```

This generates a 32-byte key encoded as URL-safe base64.

#### Storing Keys

**Development:**
- Store in `.env` file (never commit to git)
- Use `.env.example` as template

**Production:**
- Use environment variables
- Consider secrets management service (AWS Secrets Manager, HashiCorp Vault)
- Rotate keys periodically

#### Key Rotation

To rotate encryption keys:

1. Generate new key
2. Decrypt all data with old key
3. Re-encrypt with new key
4. Update `ENCRYPTION_KEY` environment variable
5. Deploy changes

Example migration script:

```python
from survivorshield.encryption import decrypt_field, encrypt_field
import os

# Set old key temporarily
old_key = os.environ['OLD_ENCRYPTION_KEY']
new_key = os.environ['ENCRYPTION_KEY']

# Decrypt with old key, encrypt with new key
for obj in MyModel.objects.all():
    os.environ['ENCRYPTION_KEY'] = old_key
    plaintext = decrypt_field(obj._encrypted_field)
    
    os.environ['ENCRYPTION_KEY'] = new_key
    obj._encrypted_field = encrypt_field(plaintext)
    obj.save()
```

### Data Flow

```
API Request → Decrypt on Server → Process → Encrypt → Store in Database
                                                            ↓
API Response ← Decrypt on Server ← Retrieve from Database
```

The server has access to plaintext during processing.

## Choosing Between Client-Side and Server-Side

### Use Client-Side Encryption When:

- ✅ Maximum privacy is required (diary entries, personal notes)
- ✅ Data doesn't need to be searched or processed server-side
- ✅ Users can manage their own passwords
- ✅ Data loss from forgotten passwords is acceptable

### Use Server-Side Encryption When:

- ✅ Need to search or filter encrypted data
- ✅ Need to perform server-side analytics
- ✅ Password recovery is required
- ✅ Simpler frontend implementation is preferred

### Hybrid Approach

You can use both:

- **Client-side**: Diary entries, personal notes
- **Server-side**: Searchable metadata, contact information

Example:
```python
class DiaryEntry(models.Model):
    # Client-side encrypted (server never sees plaintext)
    ciphertext = models.TextField()
    
    # Server-side encrypted (searchable tags)
    _encrypted_tags = models.TextField()
    tags = EncryptedTextField('_encrypted_tags')
```

## Testing Encryption

### Unit Tests

Test encryption utilities:

```python
def test_encryption_roundtrip():
    plaintext = "sensitive data"
    ciphertext = encrypt_field(plaintext)
    decrypted = decrypt_field(ciphertext)
    assert decrypted == plaintext
```

### Property-Based Tests

Test encryption properties:

```python
from hypothesis import given, strategies as st

@given(plaintext=st.text())
def test_encryption_preserves_data(plaintext):
    """For any text, encryption then decryption returns original."""
    ciphertext = encrypt_field(plaintext)
    decrypted = decrypt_field(ciphertext)
    assert decrypted == plaintext
```

### Integration Tests

Test end-to-end encryption:

```python
def test_diary_entry_encryption(client, user):
    # Client-side encryption simulation
    plaintext = "My private thoughts"
    ciphertext = encrypt_on_client(plaintext, user.password)
    
    # Store encrypted
    response = client.post('/api/diary/', {
        'ciphertext': ciphertext
    })
    
    # Retrieve and decrypt
    entry_id = response.json()['id']
    response = client.get(f'/api/diary/{entry_id}/')
    retrieved_ciphertext = response.json()['ciphertext']
    
    decrypted = decrypt_on_client(retrieved_ciphertext, user.password)
    assert decrypted == plaintext
```

## Security Best Practices

### General

1. **Always use HTTPS**: Encryption is useless without transport security
2. **Validate input**: Ensure ciphertext is properly formatted before decryption
3. **Handle errors gracefully**: Don't leak information in error messages
4. **Log carefully**: Never log plaintext or encryption keys
5. **Regular audits**: Review encryption implementation regularly

### Client-Side

1. **Strong passwords**: Enforce password requirements
2. **Unique salts**: Use per-user salts for key derivation
3. **Secure key derivation**: Use sufficient PBKDF2 iterations
4. **Clear memory**: Clear sensitive data from memory after use
5. **User education**: Explain that password loss = data loss

### Server-Side

1. **Secure key storage**: Never commit keys to version control
2. **Key rotation**: Rotate keys periodically
3. **Access control**: Limit who can access encryption keys
4. **Audit logging**: Log encryption/decryption operations
5. **Backup strategy**: Ensure encrypted backups are restorable

## Common Pitfalls

### ❌ Don't Do This

```python
# DON'T: Hardcode encryption keys
ENCRYPTION_KEY = "my-secret-key-123"

# DON'T: Log plaintext
logger.info(f"Decrypted data: {plaintext}")

# DON'T: Use weak passwords
password = "123456"

# DON'T: Reuse IVs/nonces
iv = b"000000000000"  # Always random!

# DON'T: Ignore decryption errors
try:
    decrypt_field(ciphertext)
except:
    pass  # Silent failure is dangerous
```

### ✅ Do This Instead

```python
# DO: Load keys from environment
ENCRYPTION_KEY = os.environ['ENCRYPTION_KEY']

# DO: Log safely
logger.info("Decryption successful")

# DO: Enforce strong passwords
if len(password) < 12:
    raise ValidationError("Password too weak")

# DO: Use random IVs/nonces
iv = os.urandom(12)  # Always random

# DO: Handle errors properly
try:
    plaintext = decrypt_field(ciphertext)
except EncryptionError as e:
    logger.error("Decryption failed", exc_info=True)
    raise ValidationError("Invalid encrypted data")
```

## Performance Considerations

### Client-Side

- **Key derivation is slow**: Cache derived keys when possible
- **Large data**: Consider chunking for large files
- **Mobile devices**: May need fewer PBKDF2 iterations

### Server-Side

- **Batch operations**: Decrypt/encrypt in batches when possible
- **Caching**: Cache decrypted data (carefully!) for repeated access
- **Database queries**: Encrypted fields can't be indexed for searching

## Compliance

### GDPR

- Encryption helps with "data protection by design"
- Client-side encryption supports "right to be forgotten"
- Document encryption methods in privacy policy

### HIPAA

- Encryption satisfies "encryption at rest" requirement
- Document key management procedures
- Implement access controls and audit logging

### SOC 2

- Encryption demonstrates security controls
- Document encryption policies and procedures
- Regular security audits required

## Further Reading

- [Web Crypto API Documentation](https://developer.mozilla.org/en-US/docs/Web/API/Web_Crypto_API)
- [PyNaCl Documentation](https://pynacl.readthedocs.io/)
- [OWASP Cryptographic Storage Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Cryptographic_Storage_Cheat_Sheet.html)
- [NaCl: Networking and Cryptography library](https://nacl.cr.yp.to/)

## Support

For encryption-related questions or issues:

1. Check this documentation
2. Review test cases in `tests/test_encryption.py`
3. Open an issue on the repository
