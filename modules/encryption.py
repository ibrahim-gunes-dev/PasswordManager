"""
Encryption and password generation operations
"""
import os
import random
from cryptography.fernet import Fernet

class Encryptor:
    def __init__(self):
        self.key = self._load_or_create_key()
        self.f = Fernet(self.key)

    def _load_or_create_key(self):
        """Load existing key or create new one"""
        key_file = "secret.key"
        if os.path.exists(key_file):
            with open(key_file, "rb") as f:
                return f.read()
        else:
            key = Fernet.generate_key()
            with open(key_file, "wb") as f:
                f.write(key)
            return key

    def encrypt(self, text):
        """Encrypt text data"""
        try:
            return self.f.encrypt(text.encode())
        except Exception as e:
            print(f"Encryption error: {e}")
            return None

    def decrypt(self, token):
        """Decrypt encrypted data"""
        try:
            if isinstance(token, str):
                token = token.encode()
            return self.f.decrypt(token).decode()
        except Exception as e:
            print(f"Decryption error: {e}")
            return None

# Global encryptor instance
encryptor = Encryptor()

def generate_password():
    """Generate strong random password"""
    characters = "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ1234567890!@#$%^&*()"
    return ''.join(random.choice(characters) for _ in range(12))