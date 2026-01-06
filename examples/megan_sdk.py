"""
MEGAN Python SDK
Client library for MEGAN Medical AI API
"""

import requests
from typing import List, Dict, Optional, Any


class MEGANClient:
    """
    Python SDK for MEGAN Medical AI Platform
    
    Example:
        client = MEGANClient(api_key="your_key", endpoint="https://api.megan.health")
        result = client.diagnose(
            patient_id="ANON_12345",
            symptoms=["fever", "cough"],
            medical_history="diabetes"
        )
    """
    
    def __init__(self, api_key: str, endpoint: str = "http://localhost:8000"):
        """
        Initialize MEGAN client
        
        Args:
            api_key: API authentication key
            endpoint: API endpoint URL
        """
        self.api_key = api_key
        self.endpoint = endpoint.rstrip('/')
        self.session = requests.Session()
        self.session.headers.update({
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json"
        })
    
    def health_check(self) -> Dict[str, Any]:
        """Check API health status"""
        response = self.session.get(f"{self.endpoint}/health")
        response.raise_for_status()
        return response.json()
    
    def diagnose(self,
                patient_id: str,
                symptoms: List[str],
                medical_history: Optional[str] = None,
                patient_context: Optional[str] = None,
                vitals: Optional[Dict[str, float]] = None) -> Dict[str, Any]:
        """
        Request medical diagnosis
        
        Args:
            patient_id: Anonymized patient ID
            symptoms: List of symptoms
            medical_history: Medical history
            patient_context: Additional context
            vitals: Vital signs
            
        Returns:
            Diagnosis response with evidence
        """
        payload = {
            "patient_id": patient_id,
            "symptoms": symptoms,
            "medical_history": medical_history,
            "patient_context": patient_context,
            "vitals": vitals
        }
        
        response = self.session.post(
            f"{self.endpoint}/api/v1/diagnose",
            json=payload
        )
        response.raise_for_status()
        return response.json()
    
    def research(self,
                query: str,
                filters: Optional[Dict[str, Any]] = None,
                max_results: int = 5) -> Dict[str, Any]:
        """
        Medical research query
        
        Args:
            query: Research question
            filters: Search filters
            max_results: Maximum results
            
        Returns:
            Research results with sources
        """
        payload = {
            "query": query,
            "filters": filters,
            "max_results": max_results
        }
        
        response = self.session.post(
            f"{self.endpoint}/api/v1/research",
            json=payload
        )
        response.raise_for_status()
        return response.json()
    
    def recommend_treatment(self,
                          patient_id: str,
                          condition: str,
                          age: Optional[int] = None,
                          allergies: Optional[List[str]] = None,
                          current_medications: Optional[List[str]] = None,
                          comorbidities: Optional[List[str]] = None) -> Dict[str, Any]:
        """
        Get treatment recommendations
        
        Args:
            patient_id: Patient ID
            condition: Medical condition
            age: Patient age
            allergies: Known allergies
            current_medications: Current medications
            comorbidities: Comorbid conditions
            
        Returns:
            Treatment recommendations with evidence
        """
        payload = {
            "patient_id": patient_id,
            "condition": condition,
            "age": age,
            "allergies": allergies,
            "current_medications": current_medications,
            "comorbidities": comorbidities
        }
        
        response = self.session.post(
            f"{self.endpoint}/api/v1/treatment",
            json=payload
        )
        response.raise_for_status()
        return response.json()


# Example usage
if __name__ == "__main__":
    # Initialize client
    client = MEGANClient(
        api_key="your_api_key_here",
        endpoint="http://localhost:8000"
    )
    
    # Health check
    print("Health check:", client.health_check())
    
    # Example diagnosis
    result = client.diagnose(
        patient_id="ANON_TEST12345",
        symptoms=["fever", "cough", "fatigue"],
        medical_history="Type 2 diabetes, hypertension",
        patient_context="Symptoms started 3 days ago"
    )
    
    print("\nDiagnosis Result:")
    print(result["diagnosis"])
    print(f"Confidence: {result['confidence']}")
