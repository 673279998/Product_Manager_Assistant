"""
Encryption utilities for sensitive configuration data
"""
from cryptography.fernet import Fernet
import hashlib
import platform
import uuid


def get_machine_id() -> str:
    """
    Generate a unique machine identifier based on machine characteristics
    This is used to derive the encryption key
    """
    # Combine multiple machine characteristics
    machine_info = f"{platform.node()}-{platform.machine()}-{platform.system()}"
    
    # Try to get MAC address as additional entropy
    try:
        mac = uuid.getnode()
        machine_info += f"-{mac}"
    except:
        pass
    
    return machine_info


def derive_encryption_key() -> bytes:
    """
    Derive encryption key from machine characteristics
    This ensures the key is consistent on the same machine
    """
    machine_id = get_machine_id()
    # Use SHA256 to create a 32-byte key from machine ID
    key_material = hashlib.sha256(machine_id.encode()).digest()
    # Fernet requires base64-encoded 32-byte key
    return Fernet.generate_key() if not key_material else Fernet(Fernet.generate_key()).encrypt(key_material)[:44] + b'='


def get_fernet() -> Fernet:
    """Get Fernet cipher instance with machine-derived key"""
    # For simplicity and consistency, we'll use a deterministic key derivation
    machine_id = get_machine_id()
    key_material = hashlib.sha256(machine_id.encode()).digest()
    # Convert to base64 format required by Fernet (must be 32 bytes)
    import base64
    # Use first 32 bytes and encode to URL-safe base64
    key = base64.urlsafe_b64encode(key_material[:32])
    return Fernet(key)


def encrypt_value(value: str) -> str:
    """Encrypt a string value"""
    if not value:
        return ""
    fernet = get_fernet()
    encrypted = fernet.encrypt(value.encode())
    return encrypted.decode()


def decrypt_value(encrypted_value: str) -> str:
    """Decrypt an encrypted string value"""
    if not encrypted_value:
        return ""
    try:
        fernet = get_fernet()
        decrypted = fernet.decrypt(encrypted_value.encode())
        return decrypted.decode()
    except Exception as e:
        # If decryption fails, return empty string
        # This can happen if the value wasn't encrypted or key changed
        # Log the error for debugging but continue gracefully
        import logging
        logging.warning(f"Failed to decrypt value: {e}")
        return ""
