"""
Example: Medical Diagnosis with MEGAN
"""

import asyncio
from src.rag.rag_pipeline import RAGPipeline
from src.config import get_config


async def example_diagnosis():
    """Example medical diagnosis workflow"""
    
    # Initialize
    config = get_config()
    rag_pipeline = RAGPipeline(config)
    
    # Note: This requires models and vector store to be initialized
    # Run scripts/init_database.py first
    
    try:
        rag_pipeline.initialize()
        
        # Example patient case
        symptoms = [
            "persistent cough for 2 weeks",
            "fever (38.5°C)",
            "fatigue",
            "shortness of breath"
        ]
        
        patient_context = """
        Patient is a 55-year-old male presenting with respiratory symptoms.
        Recent travel history to endemic area.
        No known allergies.
        """
        
        medical_history = """
        Type 2 Diabetes Mellitus (controlled with metformin)
        Hypertension (controlled with lisinopril)
        Former smoker (quit 5 years ago, 20 pack-year history)
        """
        
        print("=" * 60)
        print("MEGAN Medical Diagnosis Example")
        print("=" * 60)
        print("\nPatient Presentation:")
        print(f"Symptoms: {', '.join(symptoms)}")
        print(f"\nContext: {patient_context.strip()}")
        print(f"\nMedical History: {medical_history.strip()}")
        
        print("\n" + "=" * 60)
        print("Generating AI-Assisted Diagnosis...")
        print("=" * 60)
        
        # Generate diagnosis
        result = rag_pipeline.diagnose_with_evidence(
            symptoms=symptoms,
            patient_context=patient_context,
            medical_history=medical_history
        )
        
        # Display results
        print("\n📋 DIAGNOSIS:")
        print("-" * 60)
        print(result["diagnosis"])
        
        print(f"\n🎯 CONFIDENCE: {result['confidence'].upper()}")
        
        print("\n📚 EVIDENCE SOURCES:")
        print("-" * 60)
        for i, guideline in enumerate(result["evidence"]["guidelines"][:3], 1):
            print(f"\n{i}. {guideline.get('metadata', {}).get('type', 'Source').title()}")
            print(f"   {guideline['text'][:200]}...")
            print(f"   Relevance: {guideline['relevance_score']:.2f}")
        
        print("\n⚠️  DISCLAIMER:")
        print("-" * 60)
        print(result["disclaimer"])
        
    except Exception as e:
        print(f"\n❌ Error: {e}")
        print("\nNote: Make sure to run 'python scripts/init_database.py' first")
        print("and ensure models are available.")


if __name__ == "__main__":
    asyncio.run(example_diagnosis())
