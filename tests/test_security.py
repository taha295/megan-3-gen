import pytest
from src.security.encryption import MedicalDataEncryption


def test_encrypt_decrypt():
    """Test encryption and decryption"""
    encryption = MedicalDataEncryption()
    
    original_data = "Sensitive patient information"
    encrypted = encryption.encrypt_data(original_data)
    decrypted = encryption.decrypt_data(encrypted)
    
    assert encrypted != original_data
    assert decrypted == original_data


def test_key_generation():
    """Test encryption key generation"""
    key = MedicalDataEncryption.generate_key()
    
    assert isinstance(key, str)
    assert len(key) > 0


def test_different_keys():
    """Test that different keys produce different ciphertexts"""
    data = "Test data"
    
    enc1 = MedicalDataEncryption()
    encrypted1 = enc1.encrypt_data(data)
    
    enc2 = MedicalDataEncryption()
    encrypted2 = enc2.encrypt_data(data)
    
    assert encrypted1 != encrypted2


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
