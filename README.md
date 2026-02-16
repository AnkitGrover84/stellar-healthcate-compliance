# STELLAR Healthcare Compliance Tracker

A sophisticated multi-agent system for healthcare compliance monitoring, powered by LangGraph orchestration, Gemini 1.5 Flash, and AIKosh models on the IndiaAI Mission platform.

## 🏗️ Architecture Overview

STELLAR implements a 6-agent autonomous system designed to monitor healthcare institutional compliance with:
- **HIPAA** (Health Insurance Portability and Accountability Act)
- **DPDP Act** (Digital Personal Data Protection Act - India)
- **DISHA** (Guidelines for Secure/Compliant EHR systems - India)
- **NABH** (National Accreditation Board for Hospitals & Healthcare Providers - India)

### Core Agents

| Agent | Role | Primary Tool |
|-------|------|-------------|
| **Regulatory & Compliance Agent (STELLAR)** | Central orchestrator for compliance monitoring | RAG policy retrieval |
| **Data Ingestion Agent** | Normalizes institutional policies, EHR logs, operational data | Data validator |
| **Document Analysis Agent** | OCR + NLP on scanned medical reports, PDFs (Gemini Vision + Chitrarth) | Document processor |
| **Risk Identification Agent** | Detects anomalies, unauthorized access, non-compliant practices | Risk scorer (Param-1-7B-MoE) |
| **Audit Trail Agent** | Generates immutable, audit-ready compliance reports | Event logger |
| **Human-in-the-Loop Agent** | Flags high-risk issues for manual review, explainability dashboards | Escalation notifier |

## 🚀 Quick Start

### Prerequisites
- Python 3.10+
- PostgreSQL 13+
- Google Cloud credentials (Gemini 1.5 Flash API key)
- AIKosh access (optional, for specialized compliance models)

### Installation

1. **Clone and setup**:
```bash
cd stellar
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
```

2. **Configure environment**:
```bash
cp .env.template .env
# Edit .env with your API keys and database credentials
```

3. **Initialize database**:
```bash
python -m stellar.db.init_db
```

4. **Run local demo**:
```bash
stelar

 check-compliance --policy HIPAA_001
```

## 📁 Project Structure

```
stellar/
├── src/stellar/              # Main package
│   ├── agents/               # LangGraph agent definitions
│   ├── tools/                # MCP-compatible tools
│   ├── integrations/         # Google ADK, AIKosh connectors
│   ├── db/                   # PostgreSQL models, adapters
│   ├── workflows/            # LangGraph orchestration workflows
│   ├── dashboards/           # Compliance reporting dashboards
│   ├── main.py               # Entry point
│   └── cli.py                # CLI commands
├── config/                   # YAML configuration files
│   ├── agents.yaml           # Agent definitions
│   ├── compliance_rules.yaml # Compliance rule definitions
│   └── policies/             # Policy documents for RAG
├── data/                     # Data storage
│   ├── faiss_indices/        # Vector search indices
│   └── cache/                # Application cache
├── tests/                    # Test suites
│   ├── unit/                 # Unit tests
│   ├── integration/          # Integration tests
│   └── compliance/           # Compliance scenario tests
└── deploy/                   # Deployment configurations
    ├── docker/               # Docker setup
    └── cloud/                # Google Cloud Run setup
```

## 🔧 Configuration

### YAML Agent Configuration (`config/agents.yaml`)

Defines agent roles, goals, tools, and model preferences:

```yaml
regulatory_agent:
  role: "Healthcare Compliance Specialist"
  goal: "Ensure institutional data meets HIPAA and regulatory standards"
  tools: [rag_query, risk_scorer]
  preferred_model: "gemini-1.5-flash"
```

### Compliance Rules (`config/compliance_rules.yaml`)

Defines compliance violations, severity levels, and escalation paths.

## 🗄️ Database Schema

**Key Tables:**
- `agents` — Agent metadata and status
- `compliance_events` — Immutable event log (audit trail)
- `policies` — Compliance rules indexed for RAG
- `audit_logs` — Structured logs for compliance officer review
- `escalations` — High-risk issues flagged for manual review

All audit tables use:
- **Immutable design** — No updates/deletes on events (HIPAA requirement)
- **Timestamped records** — `TimestampTZ` for chronological ordering
- **Event sequencing** — Unique IDs for traceability

## 🔐 Security & Compliance

- ✅ **Immutable audit logging** — All compliance events written once, never modified
- ✅ **PII redaction** — Automatic masking of sensitive patient data in logs
- ✅ **Encryption** — Data at rest (AES-256) and in transit (TLS 1.3)
- ✅ **Role-based access** — Separate views for agents vs. compliance officers
- ✅ **7-year retention** — Compliance event logs retained per HIPAA requirements

## 🚢 Deployment

### Local Development
```bash
docker-compose -f deploy/docker/docker-compose.yml up
```

### Google Cloud Run
```bash
gcloud run deploy stellar --region us-central1 --source .
```

## 📊 Compliance Reporting

Generate compliance reports for audit:
```bash
stellar audit-report --date-range 2024-01-01:2024-12-31 --output report.pdf
```

View flagged escalations:
```bash
stellar list-escalations --severity high --status pending
```

## 🧪 Testing

```bash
# Unit tests
pytest tests/unit/ -v

# Integration tests
pytest tests/integration/ -v

# Compliance scenario tests
pytest tests/compliance/ -v

# Coverage report
pytest --cov=src/stellar tests/
```

## 📚 Documentation

- [ARCHITECTURE.md](ARCHITECTURE.md) — Detailed agent interactions, LangGraph state machines
- [COMPLIANCE_NOTES.md](COMPLIANCE_NOTES.md) — HIPAA, DPDP Act, audit trail design

## 🤝 Contributing

1. Create a feature branch: `git checkout -b feature/compliance-check`
2. Write tests for new functionality
3. Run compliance tests: `pytest tests/compliance/`
4. Submit a pull request

## 📄 License

MIT License — See LICENSE file

## 🙏 Acknowledgments

- **AIKosh Platform** — Param-1-7B-MoE and Chitrarth models
- **IndiaAI Mission** — Supporting healthcare innovation in India
- **Google Cloud** — Gemini 1.5 Flash API
- **LangChain Community** — Open-source foundation

---

**Status:** Pre-alpha (v0.1.0)  
**Last Updated:** February 2026  
**Contact:** stellar@example.com
