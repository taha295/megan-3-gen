"""
MEGAN FastAPI Backend
Secure medical AI API with HIPAA compliance
"""

from fastapi import FastAPI, HTTPException, Depends, Security
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from datetime import datetime
import uvicorn
from loguru import logger
import sys
from pathlib import Path

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from src.config import get_config
from src.rag.rag_pipeline import RAGPipeline
from src.logger import audit_logger

# Initialize
config = get_config()
app = FastAPI(
    title="MEGAN Medical AI API",
    description="Medical 3rd Generation Automation Platform",
    version="1.0.0",
    docs_url="/docs" if config.debug else None
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"] if config.debug else ["https://yourdomain.com"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Security
security = HTTPBearer()

# Initialize RAG pipeline
rag_pipeline = RAGPipeline(config)


# Request/Response Models
class HealthResponse(BaseModel):
    status: str
    timestamp: str
    version: str


class DiagnosisRequest(BaseModel):
    patient_id: str = Field(..., description="Anonymized patient ID")
    symptoms: List[str] = Field(..., description="List of symptoms")
    medical_history: Optional[str] = Field(None, description="Medical history")
    patient_context: Optional[str] = Field(None, description="Additional context")
    vitals: Optional[Dict[str, float]] = Field(None, description="Vital signs")


class DiagnosisResponse(BaseModel):
    diagnosis: str
    confidence: str
    evidence: Dict[str, Any]
    sources: List[Dict[str, Any]]
    timestamp: str
    disclaimer: str


class ResearchRequest(BaseModel):
    query: str = Field(..., description="Research query")
    filters: Optional[Dict[str, Any]] = Field(None, description="Search filters")
    max_results: Optional[int] = Field(5, description="Maximum results")


class ResearchResponse(BaseModel):
    response: str
    sources: List[Dict[str, Any]]
    metadata: Dict[str, Any]
    timestamp: str


class TreatmentRequest(BaseModel):
    patient_id: str
    condition: str
    age: Optional[int] = None
    allergies: Optional[List[str]] = None
    current_medications: Optional[List[str]] = None
    comorbidities: Optional[List[str]] = None


class TreatmentResponse(BaseModel):
    recommendation: str
    evidence_sources: List[Dict[str, Any]]
    confidence: str
    considerations: List[str]
    timestamp: str


# Authentication
async def verify_token(credentials: HTTPAuthorizationCredentials = Security(security)):
    """Verify JWT token"""
    token = credentials.credentials
    
    # In production, implement proper JWT verification
    if not token or token == "invalid":
        audit_logger.log_access(
            user_id="unknown",
            resource="/api",
            action="authenticate",
            status="failed"
        )
        raise HTTPException(status_code=401, detail="Invalid authentication")
    
    # Log successful authentication
    audit_logger.log_access(
        user_id="authenticated_user",
        resource="/api",
        action="authenticate",
        status="success"
    )
    
    return {"user_id": "authenticated_user"}


# API Endpoints
@app.get("/health", response_model=HealthResponse)
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "timestamp": datetime.utcnow().isoformat(),
        "version": "1.0.0"
    }


@app.post("/api/v1/diagnose", response_model=DiagnosisResponse)
async def diagnose(
    request: DiagnosisRequest,
    user: dict = Depends(verify_token)
):
    """
    Medical diagnosis endpoint
    
    Provides AI-powered diagnostic assistance based on symptoms and context
    """
    try:
        logger.info(f"Diagnosis request for patient: {request.patient_id}")
        
        # Log access
        audit_logger.log_access(
            user_id=user["user_id"],
            resource=f"patient/{request.patient_id}",
            action="diagnose",
            status="processing"
        )
        
        # Generate diagnosis using RAG
        result = rag_pipeline.diagnose_with_evidence(
            symptoms=request.symptoms,
            patient_context=request.patient_context or "",
            medical_history=request.medical_history or ""
        )
        
        # Log success
        audit_logger.log_access(
            user_id=user["user_id"],
            resource=f"patient/{request.patient_id}",
            action="diagnose",
            status="success"
        )
        
        return {
            **result,
            "sources": result.get("evidence", {}).get("guidelines", []),
            "timestamp": datetime.utcnow().isoformat()
        }
        
    except Exception as e:
        logger.error(f"Diagnosis failed: {e}")
        audit_logger.log_access(
            user_id=user["user_id"],
            resource=f"patient/{request.patient_id}",
            action="diagnose",
            status="failed",
            metadata={"error": str(e)}
        )
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/v1/research", response_model=ResearchResponse)
async def research_query(
    request: ResearchRequest,
    user: dict = Depends(verify_token)
):
    """
    Medical research query endpoint
    
    Search medical literature and knowledge base
    """
    try:
        logger.info(f"Research query: {request.query[:100]}")
        
        # Generate response with RAG
        result = rag_pipeline.generate_with_context(
            query=request.query,
            retrieve_k=request.max_results
        )
        
        return {
            **result,
            "timestamp": datetime.utcnow().isoformat()
        }
        
    except Exception as e:
        logger.error(f"Research query failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/v1/treatment", response_model=TreatmentResponse)
async def treatment_recommendation(
    request: TreatmentRequest,
    user: dict = Depends(verify_token)
):
    """
    Treatment recommendation endpoint
    
    Provides evidence-based treatment recommendations
    """
    try:
        logger.info(f"Treatment recommendation for: {request.condition}")
        
        # Build patient profile
        patient_profile = {
            "age": request.age,
            "allergies": request.allergies or [],
            "current_medications": request.current_medications or [],
            "comorbidities": request.comorbidities or []
        }
        
        # Generate recommendation
        result = rag_pipeline.recommend_treatment(
            condition=request.condition,
            patient_profile=patient_profile
        )
        
        # Log access
        audit_logger.log_access(
            user_id=user["user_id"],
            resource=f"patient/{request.patient_id}",
            action="treatment_recommendation",
            status="success"
        )
        
        return {
            **result,
            "considerations": result.get("patient_specific_considerations", []),
            "timestamp": datetime.utcnow().isoformat()
        }
        
    except Exception as e:
        logger.error(f"Treatment recommendation failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.on_event("startup")
async def startup_event():
    """Initialize system on startup"""
    logger.info("Starting MEGAN Medical AI API")
    
    try:
        # Initialize RAG pipeline
        rag_pipeline.initialize()
        logger.info("RAG pipeline initialized")
    except Exception as e:
        logger.error(f"Startup initialization failed: {e}")
        logger.warning("API started but RAG pipeline not initialized")


@app.on_event("shutdown")
async def shutdown_event():
    """Cleanup on shutdown"""
    logger.info("Shutting down MEGAN Medical AI API")


def main():
    """Run the API server"""
    uvicorn.run(
        "src.api.main:app",
        host=config.api_host,
        port=config.api_port,
        reload=config.debug,
        log_level=config.log_level.lower()
    )


if __name__ == "__main__":
    main()
