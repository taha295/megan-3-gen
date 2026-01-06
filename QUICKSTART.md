# MEGAN Quick Start Guide

Get MEGAN up and running in 5 minutes!

## 🚀 Quick Install

### Prerequisites
- Python 3.10+
- 8GB RAM minimum
- 20GB free disk space

### Installation

```bash
# 1. Clone repository
git clone <repository-url>
cd "offc work"

# 2. Create virtual environment
python -m venv venv

# Windows
venv\Scripts\activate

# Linux/Mac
source venv/bin/activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Configure environment
copy .env.example .env
# Edit .env with your settings (use defaults for testing)

# 5. Initialize database
python scripts/init_database.py

# 6. Start MEGAN API
python src/api/main.py
```

## 🧪 Test Your Installation

### 1. Health Check

```bash
curl http://localhost:8000/health
```

Expected response:
```json
{
  "status": "healthy",
  "timestamp": "2026-01-06T10:00:00Z",
  "version": "1.0.0"
}
```

### 2. Run Example Scripts

```bash
# Data anonymization example
python examples/example_anonymization.py

# Python SDK example
python examples/megan_sdk.py
```

### 3. Run Tests

```bash
# Run all tests
pytest tests/ -v

# Run specific test
pytest tests/test_anonymizer.py -v
```

## 📖 Basic Usage

### Python SDK

```python
from examples.megan_sdk import MEGANClient

# Initialize client
client = MEGANClient(
    api_key="your_api_key",
    endpoint="http://localhost:8000"
)

# Medical diagnosis
result = client.diagnose(
    patient_id="ANON_TEST123",
    symptoms=["fever", "cough", "fatigue"],
    medical_history="diabetes, hypertension"
)

print(result["diagnosis"])
```

### Data Anonymization

```python
from src.data.anonymizer import PatientDataAnonymizer

anonymizer = PatientDataAnonymizer()

# Anonymize text
sensitive_text = "Patient John Smith, SSN: 123-45-6789"
anonymized = anonymizer.anonymize_text(sensitive_text)

print(anonymized)  # "Patient [NAME], SSN: [SSN]"
```

### Medical Term Normalization

```python
from src.data.normalizer import MedicalTermNormalizer

normalizer = MedicalTermNormalizer()

# Expand abbreviations
text = "Patient has dm and htn"
normalized = normalizer.expand_abbreviations(text)

print(normalized)  # "Patient has diabetes mellitus and hypertension"
```

## 🐳 Docker Quick Start

```bash
# Start all services
cd deployment
docker-compose up -d

# Check status
docker-compose ps

# View logs
docker-compose logs -f megan-api

# Stop services
docker-compose down
```

## 🎯 Common Tasks

### Train a Model

```bash
python scripts/train_model.py \
  --base_model "meta-llama/Llama-2-7b-hf" \
  --data_path "data/training/medical_qa.jsonl" \
  --output_dir "models/megan_custom"
```

### Add Medical Guidelines

```python
from src.rag.vector_store import MedicalVectorStore

vector_store = MedicalVectorStore()
vector_store.initialize_embedding_model()

guidelines = [
    {
        "title": "New Clinical Guideline",
        "content": "Guideline content here...",
        "source": "Medical Organization",
        "year": "2026"
    }
]

vector_store.add_medical_guidelines(guidelines)
vector_store.save(Path("./data/vector_db"))
```

### Generate Compliance Report

```python
from src.security.compliance import ComplianceManager

compliance = ComplianceManager()
report = compliance.generate_compliance_report()

print(f"HIPAA Compliant: {all(report['hipaa_compliance'].values())}")
print(f"GDPR Compliant: {all(report['gdpr_compliance'].values())}")
```

## 📊 Monitoring

Access monitoring dashboards:

- **API Docs**: http://localhost:8000/docs (dev mode only)
- **MLflow**: http://localhost:5000
- **Grafana**: http://localhost:3000 (admin/admin)
- **Prometheus**: http://localhost:9090

## 🆘 Troubleshooting

### Issue: ModuleNotFoundError

```bash
# Ensure you're in the virtual environment
# Windows:
venv\Scripts\activate

# Install dependencies again
pip install -r requirements.txt
```

### Issue: CUDA not available

```bash
# Check PyTorch CUDA
python -c "import torch; print(torch.cuda.is_available())"

# Use CPU mode in .env
MODEL_DEVICE=cpu
```

### Issue: Port already in use

```bash
# Change port in .env
API_PORT=8001

# Or kill process on port 8000
# Windows:
netstat -ano | findstr :8000
taskkill /PID <PID> /F

# Linux:
lsof -ti:8000 | xargs kill -9
```

## 📚 Next Steps

1. **Read the full documentation**
   - [API Documentation](docs/API.md)
   - [Deployment Guide](docs/DEPLOYMENT.md)

2. **Explore examples**
   - `examples/example_diagnosis.py`
   - `examples/example_anonymization.py`
   - `examples/megan_sdk.py`

3. **Configure for production**
   - Update security keys in `.env`
   - Configure database connections
   - Set up SSL certificates

4. **Train custom models**
   - Prepare medical training data
   - Fine-tune with your data
   - Evaluate performance

## 💬 Get Help

- **Issues**: GitHub Issues
- **Email**: support@megan.health
- **Docs**: https://docs.megan.health
- **Discord**: Community server

## ⚠️ Important Reminders

- **HIPAA Compliance**: Enable audit logging and encryption in production
- **Medical Disclaimer**: MEGAN assists healthcare professionals, does not replace them
- **Security**: Change all default passwords and keys
- **Testing**: Always validate AI outputs with medical professionals

---

**Welcome to MEGAN! 🏥 Let's advance medical AI together!**
