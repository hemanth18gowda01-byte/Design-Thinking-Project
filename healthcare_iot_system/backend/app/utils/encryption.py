from cryptography.fernet import Fernet
from app.config import settings
import base64
import hashlib

class EncryptionUtils:
    """Data Encryption Utilities for sensitive information"""
    
    def __init__(self):
        # Derive a 32-byte key from the settings encryption key
        key = hashlib.sha256(settings.ENCRYPTION_KEY.encode()).digest()
        self.cipher_suite = Fernet(base64.urlsafe_b64encode(key))
    
    def encrypt(self, plaintext: str) -> str:
        """Encrypt plaintext"""
        if not plaintext:
            return None
        encrypted = self.cipher_suite.encrypt(plaintext.encode())
        return encrypted.decode()
    
    def decrypt(self, encrypted_text: str) -> str:
        """Decrypt encrypted text"""
        if not encrypted_text:
            return None
        try:
            decrypted = self.cipher_suite.decrypt(encrypted_text.encode())
            return decrypted.decode()
        except Exception as e:
            print(f"Decryption error: {e}")
            return None

encryption = EncryptionUtils()
