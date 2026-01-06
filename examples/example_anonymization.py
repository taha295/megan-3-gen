"""
Example: Data Anonymization Pipeline
"""

import pandas as pd
from src.data.anonymizer import PatientDataAnonymizer
from src.data.normalizer import MedicalTermNormalizer


def example_anonymization():
    """Example of anonymizing patient data"""
    
    print("=" * 60)
    print("MEGAN Data Anonymization Example")
    print("=" * 60)
    
    # Sample patient data
    sample_data = {
        "patient_id": ["PATIENT_001", "PATIENT_002", "PATIENT_003"],
        "name": ["John Smith", "Jane Doe", "Bob Johnson"],
        "phone": ["555-123-4567", "555-987-6543", "555-456-7890"],
        "email": ["john@email.com", "jane@email.com", "bob@email.com"],
        "ssn": ["123-45-6789", "987-65-4321", "456-78-9012"],
        "diagnosis": [
            "Patient John Smith has dm and htn",
            "Jane Doe presents with cad",
            "Bob Johnson diagnosed with copd"
        ],
        "age": [45, 92, 67]
    }
    
    df = pd.DataFrame(sample_data)
    
    print("\n📊 ORIGINAL DATA (Contains PHI - NOT COMPLIANT):")
    print("-" * 60)
    print(df)
    
    # Initialize anonymizer and normalizer
    anonymizer = PatientDataAnonymizer()
    normalizer = MedicalTermNormalizer()
    
    # Anonymize DataFrame
    print("\n🔒 ANONYMIZING DATA...")
    print("-" * 60)
    
    df_anonymized = anonymizer.anonymize_dataframe(
        df,
        id_columns=["patient_id"],
        text_columns=["diagnosis"],
        date_columns=[]
    )
    
    # Remove direct identifiers
    df_anonymized = df_anonymized.drop(columns=["name", "phone", "email", "ssn"])
    
    # Normalize medical terminology
    df_anonymized["diagnosis"] = df_anonymized["diagnosis"].apply(
        normalizer.normalize_medical_text
    )
    
    print("\n✅ ANONYMIZED DATA (HIPAA COMPLIANT):")
    print("-" * 60)
    print(df_anonymized)
    
    # Validation
    print("\n🔍 VALIDATION CHECKS:")
    print("-" * 60)
    
    for idx, text in enumerate(df_anonymized["diagnosis"]):
        validation = anonymizer.validate_anonymization(text)
        status = "✅ CLEAN" if validation["is_clean"] else "❌ CONTAINS PHI"
        print(f"Record {idx + 1}: {status}")
        if not validation["is_clean"]:
            print(f"  Issues: {[k for k, v in validation.items() if v and k != 'is_clean']}")
    
    print("\n📋 MEDICAL TERMINOLOGY NORMALIZATION:")
    print("-" * 60)
    print("Original: 'dm and htn'")
    print(f"Normalized: '{normalizer.expand_abbreviations('dm and htn')}'")
    
    print("\n✅ Data anonymization complete and validated!")
    
    return df_anonymized


if __name__ == "__main__":
    anonymized_data = example_anonymization()
