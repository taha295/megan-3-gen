import pytest
from src.data.anonymizer import PatientDataAnonymizer


def test_anonymize_patient_id():
    """Test patient ID anonymization"""
    anonymizer = PatientDataAnonymizer()
    
    original_id = "PATIENT_12345"
    anon_id = anonymizer.generate_anonymous_id(original_id)
    
    assert anon_id.startswith("ANON_")
    assert len(anon_id) == 17
    assert anon_id != original_id


def test_remove_phone_numbers():
    """Test phone number removal"""
    anonymizer = PatientDataAnonymizer()
    
    text = "Patient contact: 123-456-7890 or (555) 123-4567"
    anonymized = anonymizer.remove_phone_numbers(text)
    
    assert "123-456-7890" not in anonymized
    assert "[PHONE]" in anonymized


def test_remove_email():
    """Test email removal"""
    anonymizer = PatientDataAnonymizer()
    
    text = "Email: patient@example.com"
    anonymized = anonymizer.remove_email_addresses(text)
    
    assert "patient@example.com" not in anonymized
    assert "[EMAIL]" in anonymized


def test_remove_ssn():
    """Test SSN removal"""
    anonymizer = PatientDataAnonymizer()
    
    text = "SSN: 123-45-6789"
    anonymized = anonymizer.remove_ssn(text)
    
    assert "123-45-6789" not in anonymized
    assert "[SSN]" in anonymized


def test_validation():
    """Test anonymization validation"""
    anonymizer = PatientDataAnonymizer()
    
    clean_text = "Patient presents with fever and cough"
    validation = anonymizer.validate_anonymization(clean_text)
    
    assert validation["is_clean"] == True
    
    dirty_text = "Patient email: test@example.com, phone: 123-456-7890"
    validation = anonymizer.validate_anonymization(dirty_text)
    
    assert validation["is_clean"] == False


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
