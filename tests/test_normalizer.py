import pytest
from src.data.normalizer import MedicalTermNormalizer


def test_expand_abbreviations():
    """Test medical abbreviation expansion"""
    normalizer = MedicalTermNormalizer()
    
    text = "Patient has dm and htn"
    normalized = normalizer.expand_abbreviations(text)
    
    assert "diabetes mellitus" in normalized.lower()
    assert "hypertension" in normalized.lower()


def test_normalize_dosages():
    """Test dosage normalization"""
    normalizer = MedicalTermNormalizer()
    
    text = "Prescribed 500mg twice daily"
    normalized = normalizer.normalize_dosages(text)
    
    assert "milligram" in normalized.lower()


def test_icd10_mapping():
    """Test ICD-10 code mapping"""
    normalizer = MedicalTermNormalizer()
    
    code = normalizer.map_to_icd10("diabetes mellitus")
    assert code == "E11"
    
    code = normalizer.map_to_icd10("hypertension")
    assert code == "I10"


def test_extract_medical_concepts():
    """Test medical concept extraction"""
    normalizer = MedicalTermNormalizer()
    
    text = "Patient has diabetes and is taking aspirin"
    concepts = normalizer.extract_medical_concepts(text)
    
    assert "diabetes" in [c.lower() for c in concepts["conditions"]]
    assert "aspirin" in [m.lower() for m in concepts["medications"]]


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
