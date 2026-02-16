# STELLAR Quick Start Guide

Get started with STELLAR Healthcare Compliance Tracker in minutes.

## Prerequisites

- Python 3.10+
- PostgreSQL 13+ (or use Docker Compose)
- Google API Key for Gemini 1.5 Flash
- Git

## Installation

### 1. Clone and Setup

```bash
# Navigate to the stellar directory
cd stellar

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### 2. Configure Environment

```bash
# Copy environment template
cp .env.template .env

# Edit .env with your credentials
# - GOOGLE_API_KEY=your-gemini-api-key
# - Database credentials
# - (Optional) AIKosh endpoints if using Param-1-7B-MoE or Chitrarth
```

### 3. Set up Database (Local Development)

**Option A: Using Docker Compose (Recommended)**
```bash
docker-compose -f deploy/docker/docker-compose.yml up -d
```

**Option B: Manual PostgreSQL Setup**
```bash
# Create database
createdb stellar_healthcare

# Initialize schema
psql stellar_healthcare < deploy/docker/init_db.sql
```

## Quick Start

### Via CLI

```bash
# Check a compliance policy
stellar check-compliance HIPAA_001

# With institutional data file
stellar check-compliance HIPAA_001 --data-file data/ehr_sample.json

# List escalations
stellar list-escalations --severity CRITICAL --status pending

# Generate audit report
stellar audit-report --date-range 2024-01-01:2026-02-12 --output report.pdf
```

### Via Python API

```python
import asyncio
from stellar.main import get_stellar
from stellar.types import ComplianceCheckRequest

async def run_compliance_check():
    # Initialize STELLAR
    stellar = await get_stellar()
    
    # Create compliance check request
    request = ComplianceCheckRequest(
        request_id="demo-001",
        policy_id="HIPAA_001",
        institutional_data={
            "institution_id": "hosp-123",
            "institution_type": "general_hospital",
            "data_type": "ehr_logs",
            "records": [
                {
                    "id": "log-001",
                    "user_id": "user-123",
                    "patient_id": "patient-456",
                    "action": "read",
                    "timestamp": "2026-02-12T10:00:00Z"
                }
            ]
        }
    )
    
    # Execute compliance check
    result = await stellar.check_compliance(request)
    print(result)
    
    await stellar.shutdown()

# Run
asyncio.run(run_compliance_check())
```

## Running Tests

```bash
# Unit tests
pytest tests/unit/ -v

# Integration tests
pytest tests/integration/ -v

# Compliance scenario tests
pytest tests/compliance/ -v

# All tests with coverage
pytest --cov=src/stellar tests/
```

## Architecture Overview

STELLAR implements 6 autonomous agents orchestrated by LangGraph:

1. **Data Ingestion Agent** — Normalizes institutional data
2. **Document Analysis Agent** — OCR/NLP on medical documents
3. **Regulatory Agent** — Queries compliance policies via RAG
4. **Risk Identification Agent** — Detects violations (Param-1-7B or Gemini)
5. **Audit Trail Agent** — Creates immutable compliance logs
6. **Human-in-the-Loop Agent** — Escalates high-risk findings

## Key Features

✅ **Multi-Agent Orchestration** — LangGraph-based workflow automation  
✅ **Immutable Audit Trail** — PostgreSQL with tamper detection  
✅ **PII Redaction** — DPDP Act compliance  
✅ **RAG-Powered Policy Retrieval** — FAISS vector search  
✅ **Vision Model Integration** — Gemini 1.5 Flash + Chitrarth VLM  
✅ **Specialized LLM Support** — AIKosh Param-1-7B-MoE fallback  
✅ **Compliance Monitoring** — Real-time HIPAA/DPDP/DISHA/NABH checks  
✅ **Scalable Cloud Deployment** — Google Cloud Run ready  

## Configuration

### Compliance Rules

Edit `config/compliance_rules.yaml` to add/modify compliance rules:

```yaml
custom_rule:
  id: "CUSTOM_001"
  name: "Custom Compliance Rule"
  regulation: "Your Regulation Reference"
  severity_levels:
    critical: "Description"
  escalation_action: "notify_compliance_officer"
```

### Agent Configuration

Edit `config/agents.yaml` to customize agent roles and tools.

## Environment Variables

```bash
# Google Cloud
GCP_PROJECT_ID=your-project
GOOGLE_API_KEY=your-api-key

# Database
DATABASE_URL=postgresql://user:password@host:5432/stellar_healthcare

# AIKosh (Optional)
AIKOSH_PARAM_ENDPOINT=https://aikosh-api/param-1-7b
AIKOSH_CHITRARTH_ENDPOINT=https://aikosh-api/chitrarth
AIKOSH_API_KEY=your-key

# Configuration
FAISS_INDEX_PATH=./data/faiss_indices/compliance_policies.faiss
POLICY_EMBED_MODEL=sentence-transformers/all-MiniLM-L6-v2
```

## Next Steps

1. **Load Compliance Policies**: Add organization-specific policies to `config/policies/`
2. **Configure Database**: Set up PostgreSQL and run schema initialization
3. **Customize Rules**: Modify `config/compliance_rules.yaml` for your requirements
4. **Run Pilot**: Test with sample institutional data
5. **Deploy**: Use Docker Compose or Cloud Run for production

## Troubleshooting

### Database Connection Failed
```bash
# Check PostgreSQL is running
psql -U stellar_user -d stellar_healthcare -c "SELECT 1"

# Or with Docker
docker-compose logs postgres
```

### Gemini API Errors
```bash
# Verify API key
export GOOGLE_API_KEY=your-key
python -c "import google.generativeai; print('OK')"
```

### FAISS Index Issues
```bash
# Recreate FAISS index
python -m stellar.rag.indexer
```

## Support & Documentation

- **Full Architecture**: See [ARCHITECTURE.md](ARCHITECTURE.md)
- **Compliance Details**: See [COMPLIANCE_NOTES.md](COMPLIANCE_NOTES.md)
- **API Reference**: See [README.md](README.md)

## License

MIT License - See LICENSE file

---

**Ready to get compliance-checked?** 🚀 Start with the CLI:

```bash
stellar check-compliance HIPAA_001 --institution-id your-hospital-id
```
