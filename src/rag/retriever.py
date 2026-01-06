"""
Medical Retriever
Retrieve relevant medical knowledge
"""

from typing import List, Dict, Optional, Any
from loguru import logger

from ..config import get_config
from .vector_store import MedicalVectorStore


class MedicalRetriever:
    """
    Retrieve relevant medical information for queries
    """
    
    def __init__(self, config: Optional[Any] = None):
        self.config = config or get_config()
        self.vector_store = MedicalVectorStore(config)
        
    def initialize(self, vector_store_path: str = None):
        """
        Initialize retriever with vector store
        
        Args:
            vector_store_path: Path to existing vector store
        """
        if vector_store_path:
            self.vector_store.load(vector_store_path)
        else:
            self.vector_store.initialize_embedding_model()
        
        logger.info("Medical retriever initialized")
    
    def retrieve_context(self,
                        query: str,
                        top_k: int = None) -> List[Dict[str, Any]]:
        """
        Retrieve relevant medical context
        
        Args:
            query: Medical query
            top_k: Number of documents to retrieve
            
        Returns:
            List of relevant documents with metadata
        """
        top_k = top_k or self.config.top_k_retrieval
        
        logger.info(f"Retrieving context for query: {query[:100]}...")
        
        # Search vector store
        results = self.vector_store.search(query, k=top_k)
        
        # Format results
        contexts = []
        for doc, score, metadata in results:
            contexts.append({
                "text": doc,
                "relevance_score": score,
                "metadata": metadata
            })
        
        logger.info(f"Retrieved {len(contexts)} relevant documents")
        return contexts
    
    def retrieve_for_diagnosis(self,
                              symptoms: List[str],
                              patient_history: str = "") -> Dict[str, Any]:
        """
        Retrieve information relevant for diagnosis
        
        Args:
            symptoms: List of symptoms
            patient_history: Patient medical history
            
        Returns:
            Dictionary with retrieved information
        """
        # Construct query
        query = f"Symptoms: {', '.join(symptoms)}. Medical history: {patient_history}"
        
        # Retrieve contexts
        contexts = self.retrieve_context(query, top_k=10)
        
        # Filter and rank by relevance
        diagnosis_info = {
            "guidelines": [],
            "research": [],
            "case_studies": []
        }
        
        for ctx in contexts:
            metadata_type = ctx["metadata"].get("type", "unknown")
            if metadata_type == "guideline":
                diagnosis_info["guidelines"].append(ctx)
            elif metadata_type == "research":
                diagnosis_info["research"].append(ctx)
            elif metadata_type == "case_study":
                diagnosis_info["case_studies"].append(ctx)
        
        return diagnosis_info
    
    def retrieve_treatment_options(self,
                                  condition: str,
                                  contraindications: List[str] = None) -> List[Dict]:
        """
        Retrieve treatment options for a condition
        
        Args:
            condition: Medical condition
            contraindications: List of contraindications
            
        Returns:
            List of treatment options with evidence
        """
        query = f"Treatment options for {condition}"
        if contraindications:
            query += f". Contraindications: {', '.join(contraindications)}"
        
        contexts = self.retrieve_context(query, top_k=15)
        
        # Filter for treatment-related content
        treatments = [
            ctx for ctx in contexts
            if "treatment" in ctx["text"].lower() or "therapy" in ctx["text"].lower()
        ]
        
        return treatments
    
    def retrieve_drug_interactions(self,
                                  medications: List[str]) -> List[Dict]:
        """
        Retrieve drug interaction information
        
        Args:
            medications: List of medications
            
        Returns:
            List of interaction warnings
        """
        query = f"Drug interactions: {', '.join(medications)}"
        
        contexts = self.retrieve_context(query, top_k=20)
        
        # Filter for interaction-related content
        interactions = [
            ctx for ctx in contexts
            if "interaction" in ctx["text"].lower() or "contraindication" in ctx["text"].lower()
        ]
        
        return interactions
