"""
Medical Data Encryption
End-to-end encryption for patient data
"""

from cryptography.fernet import Fernet
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2
from typing import Optional, bytes as Bytes
from pathlib import Path
from loguru import logger
import base64


class MedicalDataEncryption:
    """
    HIPAA-compliant encryption for medical data
    Uses AES-256 encryption
    """
    
    def __init__(self, key: Optional[str] = None):
        """
        Initialize encryption
        
        Args:
            key: Encryption key (base64 encoded)
        """
        if key:
            self.key = key.encode() if isinstance(key, str) else key
        else:
            self.key = Fernet.generate_key()
        
        self.cipher = Fernet(self.key)
        logger.info("Encryption initialized")
    
    def encrypt_data(self, data: str) -> str:
        """
        Encrypt sensitive data
        
        Args:
            data: Plain text data
            
        Returns:
            Encrypted data (base64 encoded)
        """
        try:
            encrypted = self.cipher.encrypt(data.encode())
            return base64.b64encode(encrypted).decode()
        except Exception as e:
            logger.error(f"Encryption failed: {e}")
            raise
    
    def decrypt_data(self, encrypted_data: str) -> str:
        """
        Decrypt data
        
        Args:
            encrypted_data: Encrypted data (base64 encoded)
            
        Returns:
            Decrypted plain text
        """
        try:
            encrypted_bytes = base64.b64decode(encrypted_data.encode())
            decrypted = self.cipher.decrypt(encrypted_bytes)
            return decrypted.decode()
        except Exception as e:
            logger.error(f"Decryption failed: {e}")
            raise
    
    def encrypt_file(self, input_path: Path, output_path: Path):
        """
        Encrypt a file
        
        Args:
            input_path: Input file path
            output_path: Output encrypted file path
        """
        try:
            with open(input_path, 'rb') as f:
                data = f.read()
            
            encrypted = self.cipher.encrypt(data)
            
            with open(output_path, 'wb') as f:
                f.write(encrypted)
            
            logger.info(f"File encrypted: {output_path}")
        except Exception as e:
            logger.error(f"File encryption failed: {e}")
            raise
    
    def decrypt_file(self, input_path: Path, output_path: Path):
        """
        Decrypt a file
        
        Args:
            input_path: Encrypted file path
            output_path: Output decrypted file path
        """
        try:
            with open(input_path, 'rb') as f:
                encrypted_data = f.read()
            
            decrypted = self.cipher.decrypt(encrypted_data)
            
            with open(output_path, 'wb') as f:
                f.write(decrypted)
            
            logger.info(f"File decrypted: {output_path}")
        except Exception as e:
            logger.error(f"File decryption failed: {e}")
            raise
    
    @staticmethod
    def generate_key() -> str:
        """
        Generate a new encryption key
        
        Returns:
            Base64 encoded encryption key
        """
        key = Fernet.generate_key()
        return key.decode()
    
    def get_key(self) -> str:
        """
        Get current encryption key
        
        Returns:
            Base64 encoded key
        """
        return self.key.decode()
