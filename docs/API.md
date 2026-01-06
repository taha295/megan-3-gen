# MEGAN API Documentation

## Authentication

All API endpoints (except `/health`) require authentication using Bearer tokens.

```bash
curl -H "Authorization: Bearer YOUR_API_KEY" \
     https://api.megan.health/api/v1/diagnose
```

## Endpoints

### Health Check

**GET** `/health`

Check API health status.

**Response:**
```json
{
  "status": "healthy",
  "timestamp": "2026-01-06T10:00:00Z",
  "version": "1.0.0"
}
```

---

### Medical Diagnosis

**POST** `/api/v1/diagnose`

Get AI-powered diagnostic assistance.

**Request:**
```json
{
  "patient_id": "ANON_12345ABC",
  "symptoms": ["fever", "cough", "fatigue"],
  "medical_history": "Type 2 diabetes, hypertension",
  "patient_context": "Symptoms started 3 days ago",
  "vitals": {
    "temperature": 38.5,
    "heart_rate": 95,
    "blood_pressure_systolic": 140,
    "blood_pressure_diastolic": 90
  }
}
```

**Response:**
```json
{
  "diagnosis": "Based on the presented symptoms and medical history...",
  "confidence": "high",
  "evidence": {
    "guidelines": [...],
    "research": [...],
    "case_studies": [...]
  },
  "sources": [...],
  "timestamp": "2026-01-06T10:00:00Z",
  "disclaimer": "This is AI-generated information. Always consult qualified healthcare professionals."
}
```

---

### Research Query

**POST** `/api/v1/research`

Search medical literature and knowledge base.

**Request:**
```json
{
  "query": "Latest treatment protocols for Type 2 Diabetes",
  "filters": {
    "year": 2024,
    "source": "peer_reviewed"
  },
  "max_results": 10
}
```

**Response:**
```json
{
  "response": "Current evidence-based treatment protocols...",
  "sources": [
    {
      "text": "Treatment guideline content...",
      "relevance_score": 0.95,
      "metadata": {
        "type": "guideline",
        "source": "ADA",
        "year": "2024"
      }
    }
  ],
  "metadata": {
    "num_sources": 10,
    "avg_relevance": 0.87
  },
  "timestamp": "2026-01-06T10:00:00Z"
}
```

---

### Treatment Recommendation

**POST** `/api/v1/treatment`

Get evidence-based treatment recommendations.

**Request:**
```json
{
  "patient_id": "ANON_12345ABC",
  "condition": "Type 2 Diabetes Mellitus",
  "age": 55,
  "allergies": ["penicillin", "sulfa"],
  "current_medications": ["metformin", "lisinopril"],
  "comorbidities": ["hypertension", "chronic kidney disease stage 2"]
}
```

**Response:**
```json
{
  "recommendation": "Based on current evidence and patient profile...",
  "evidence_sources": [...],
  "confidence": "high",
  "considerations": [
    "Avoid sulfa-based medications due to allergy",
    "Monitor kidney function with metformin use"
  ],
  "timestamp": "2026-01-06T10:00:00Z"
}
```

---

## Error Responses

### 400 Bad Request
```json
{
  "detail": "Invalid request format"
}
```

### 401 Unauthorized
```json
{
  "detail": "Invalid authentication"
}
```

### 500 Internal Server Error
```json
{
  "detail": "Internal server error message"
}
```

---

## Rate Limiting

- Default: 60 requests per minute
- Burst: 10 requests
- Headers include rate limit information

---

## Python SDK Example

```python
from megan_sdk import MEGANClient

client = MEGANClient(
    api_key="your_api_key",
    endpoint="https://api.megan.health"
)

# Diagnosis
result = client.diagnose(
    patient_id="ANON_12345",
    symptoms=["fever", "cough"],
    medical_history="diabetes"
)

print(result["diagnosis"])
```

---

## Compliance

- All data is encrypted in transit (TLS 1.3)
- Patient data is anonymized
- HIPAA audit logging enabled
- GDPR compliant data handling
