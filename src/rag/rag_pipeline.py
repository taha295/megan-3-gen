"""
RAG Pipeline
Complete retrieval-augmented generation workflow
"""

from typing import Dict, List, Optional, Any
from loguru import logger

from ..config import get_config
from ..models.inference import MedicalInferenceEngine
from .retriever import MedicalRetriever


class RAGPipeline:
    """
    Complete RAG pipeline for medical inference
    """
    
    def __init__(self, config: Optional[Any] = None):
        self.config = config or get_config()
        self.retriever = MedicalRetriever(config)
        self.inference_engine = MedicalInferenceEngine(config)
        
    def initialize(self, 
                  model_path: str = None,
                  vector_store_path: str = None):
        """
        Initialize RAG pipeline
        
        Args:
            model_path: Path to model
            vector_store_path: Path to vector store
        """
        logger.info("Initializing RAG pipeline")
        
        # Initialize retriever
        self.retriever.initialize(vector_store_path)
        
        # Load model
        self.inference_engine.load_model(model_path)
        
        logger.info("RAG pipeline ready")
    
    def generate_with_context(self,
                             query: str,
                             retrieve_k: int = 5) -> Dict[str, Any]:
        """
        Generate response with retrieved context
        
        Args:
            query: User query
            retrieve_k: Number of documents to retrieve
            
        Returns:
            Dictionary with response and sources
        """
        logger.info(f"Processing RAG query: {query[:100]}...")
        
        # Retrieve relevant context
        contexts = self.retriever.retrieve_context(query, top_k=retrieve_k)
        
        # Build augmented prompt
        context_text = "\n\n".join([
            f"[Source {i+1}]: {ctx['text']}"
            for i, ctx in enumerate(contexts)
        ])
        
        augmented_prompt = f"""### Medical Knowledge Base:
{context_text}

### Medical Query:
{query}

### Medical Response (based on above sources):
"""
        
        # Generate response
        response = self.inference_engine.generate_response(
            augmented_prompt,
            temperature=0.3,  # Lower temperature for factual accuracy
            max_new_tokens=512
        )
        
        return {
            "response": response,
            "sources": contexts,
            "confidence": self._calculate_confidence(contexts),
            "metadata": {
                "num_sources": len(contexts),
                "avg_relevance": sum(c["relevance_score"] for c in contexts) / len(contexts) if contexts else 0
            }
        }
    
    def diagnose_with_evidence(self,
                               symptoms: List[str],
                               patient_context: str = "",
                               medical_history: str = "") -> Dict[str, Any]:
        """
        Generate diagnosis with medical evidence
        
        Args:
            symptoms: List of symptoms
            patient_context: Patient context
            medical_history: Medical history
            
        Returns:
            Diagnosis with evidence and sources
        """
        logger.info(f"Diagnosis request for symptoms: {symptoms}")
        
        # Retrieve diagnosis-relevant information
        diagnosis_info = self.retriever.retrieve_for_diagnosis(symptoms, medical_history)
        
        # Build comprehensive prompt
        guidelines_text = "\n".join([
            g["text"] for g in diagnosis_info["guidelines"][:3]
        ])
        
        research_text = "\n".join([
            r["text"] for r in diagnosis_info["research"][:3]
        ])
        
        prompt = f"""### Medical Guidelines:
{guidelines_text}

### Research Evidence:
{research_text}

### Patient Presentation:
Symptoms: {', '.join(symptoms)}
Context: {patient_context}
Medical History: {medical_history}

### Clinical Assessment:
Based on the above medical evidence and patient presentation, provide a comprehensive clinical assessment including:
1. Differential diagnoses (ranked by likelihood)
2. Recommended diagnostic tests
3. Clinical reasoning
4. Red flags to monitor

Assessment:
"""
        
        # Generate diagnosis
        diagnosis = self.inference_engine.generate_response(
            prompt,
            temperature=0.2,  # Very low temperature for medical accuracy
            max_new_tokens=800
        )
        
        return {
            "diagnosis": diagnosis,
            "evidence": {
                "guidelines": diagnosis_info["guidelines"][:3],
                "research": diagnosis_info["research"][:3],
                "case_studies": diagnosis_info["case_studies"][:2]
            },
            "confidence": self._calculate_confidence(
                diagnosis_info["guidelines"] + diagnosis_info["research"]
            ),
            "disclaimer": "This is AI-generated information. Always consult qualified healthcare professionals."
        }
    
    def recommend_treatment(self,
                          condition: str,
                          patient_profile: Dict[str, Any]) -> Dict[str, Any]:
        """
        Recommend treatment with evidence
        
        Args:
            condition: Medical condition
            patient_profile: Patient information (age, allergies, etc.)
            
        Returns:
            Treatment recommendations with evidence
        """
        logger.info(f"Treatment recommendation for: {condition}")
        
        # Get contraindications
        contraindications = patient_profile.get("allergies", [])
        contraindications.extend(patient_profile.get("contraindications", []))
        
        # Retrieve treatment options
        treatments = self.retriever.retrieve_treatment_options(
            condition,
            contraindications
        )
        
        # Build prompt
        treatment_text = "\n\n".join([
            f"Option {i+1}: {t['text']}"
            for i, t in enumerate(treatments[:5])
        ])
        
        prompt = f"""### Evidence-Based Treatment Options:
{treatment_text}

### Patient Profile:
Age: {patient_profile.get('age', 'N/A')}
Allergies: {', '.join(patient_profile.get('allergies', []))}
Current Medications: {', '.join(patient_profile.get('current_medications', []))}
Comorbidities: {', '.join(patient_profile.get('comorbidities', []))}

### Condition:
{condition}

### Treatment Recommendation:
Based on the evidence and patient profile, provide:
1. Primary treatment recommendation
2. Alternative options
3. Monitoring requirements
4. Expected outcomes
5. Contraindications and warnings

Recommendation:
"""
        
        recommendation = self.inference_engine.generate_response(
            prompt,
            temperature=0.2,
            max_new_tokens=700
        )
        
        return {
            "recommendation": recommendation,
            "evidence_sources": treatments[:5],
            "patient_specific_considerations": contraindications,
            "confidence": self._calculate_confidence(treatments)
        }
    
    def _calculate_confidence(self, contexts: List[Dict]) -> str:
        """
        Calculate confidence level based on retrieved contexts
        
        Args:
            contexts: List of retrieved contexts
            
        Returns:
            Confidence level (high, medium, low)
        """
        if not contexts:
            return "low"
        
        avg_score = sum(c.get("relevance_score", 0) for c in contexts) / len(contexts)
        
        if avg_score < 0.3:
            return "high"
        elif avg_score < 0.6:
            return "medium"
        else:
            return "low"
