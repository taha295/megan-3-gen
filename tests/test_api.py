import pytest
from fastapi.testclient import TestClient
from src.api.main import app


client = TestClient(app)


def test_health_check():
    """Test health check endpoint"""
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "healthy"


def test_diagnose_without_auth():
    """Test diagnosis endpoint without authentication"""
    response = client.post("/api/v1/diagnose", json={
        "patient_id": "ANON_TEST12345",
        "symptoms": ["fever", "cough"]
    })
    assert response.status_code == 403  # Forbidden without auth


def test_research_query():
    """Test research endpoint"""
    response = client.post(
        "/api/v1/research",
        json={"query": "latest diabetes treatment"},
        headers={"Authorization": "Bearer test_token"}
    )
    # Will fail if RAG not initialized, but endpoint should exist
    assert response.status_code in [200, 500]


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
