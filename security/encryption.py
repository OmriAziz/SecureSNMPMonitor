import os
from cryptography.fernet import Fernet
import hashlib
import sqlite3

KEY_FILE = "security.key"

def get_or_create_key():
    """Gets the existing Fernet key or creates a new one if it doesn't exist."""
    if not os.path.exists(KEY_FILE):
        key = Fernet.generate_key()
        with open(KEY_FILE, "wb") as key_file:
            key_file.write(key)
    else:
        with open(KEY_FILE, "rb") as key_file:
            key = key_file.read()
    return key

# Initialize Cipher
_cipher_suite = Fernet(get_or_create_key())

def encrypt_data(data: str) -> str:
    """Encrypts a string and returns the base64 encoded string."""
    if not data:
        return ""
    return _cipher_suite.encrypt(data.encode('utf-8')).decode('utf-8')

def decrypt_data(encrypted_data: str) -> str:
    """Decrypts a base64 encoded encrypted string."""
    if not encrypted_data:
        return ""
    try:
        return _cipher_suite.decrypt(encrypted_data.encode('utf-8')).decode('utf-8')
    except Exception:
        return ""

def hash_password(password: str) -> str:
    """Hashes a password using SHA-256."""
    return hashlib.sha256(password.encode('utf-8')).hexdigest()

def verify_password(stored_hash: str, provided_password: str) -> bool:
    """Verifies a password against a stored hash."""
    return stored_hash == hash_password(provided_password)
