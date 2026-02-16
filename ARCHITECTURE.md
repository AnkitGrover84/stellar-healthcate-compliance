# STELLAR Architecture Design

## System Architecture Overview

```
┌─────────────────────────────────────────────────────────────┐
│                    LangGraph Orchestrator                   │
│              (Supervisor + State Machine Router)            │
└─────────────────────────────────────────────────────────────┘
                              │
        ┌─────────────────────┼─────────────────────┐
        │                     │                     │
        ▼                     ▼                     ▼
┌──────────────────┐┌──────────────────┐┌──────────────────┐
│ Data Ingestion   ││Document Analysis ││Risk Identification│
│ Agent            ││ Agent             ││ Agent            │
│                  ││(Gemini Vision)    ││(Param-1-7B-MoE) │
└──────────────────┘└──────────────────┘└──────────────────┘
        │                     │                     │
        └─────────────────────┼─────────────────────┘
                              │
                        ┌─────▼─────┐
                        │ Regulatory│
                        │  Agent    │
                        │(RAG Query)│
                        └─────┬─────┘
                              │
                    ┌─────────┴─────────┐
                    │                   │
                    ▼                   ▼
            ┌──────────────────┐┌──────────────────┐
            │ Audit Trail      ││Human-in-the-Loop│
            │ Agent            ││ Agent            │
            │(Event Logger)    ││(Escalation)      │
            └──────────────────┘└──────────────────┘
                    │                   │
                    └─────────┬─────────┘
                              │
                    ┌─────────▼─────────┐
                    │  PostgreSQL DB    │
                    │ (Immutable Logs)  │
                    └───────────────────┘
```

## Agent-to-Agent Communication Flow

### Scenario: Healthcare Compliance Check

```
1. USER REQUEST
   └─> /compliance/check {"policy": "HIPAA_001", "data": {...}}

2. ORCHESTRATOR RECEIVES
   └─> Initializes LangGraph state machine
   └─> State: {"request_id": "uuid", "status": "intake", "events": []}

3. DATA INGESTION AGENT
   └─> Input: Raw institutional data
   └─> Process: Normalize format, validate schema
   └─> Output: Normalized data → State update
   └─> Next: Route to Document Analysis OR Risk Identification

4. DOCUMENT ANALYSIS AGENT (if PDF/scanned docs present)
   └─> Input: Scanned medical reports, PDFs
   └─> Tool: Gemini Vision (primary) OR Chitrarth (specialized medical)
   └─> Process: Extract text, entities, structure
   └─> Output: Structured document data → State update
   └─> Next: Risk Identification Agent

5. REGULATORY AGENT (parallel RAG query)
   └─> Input: Compliance policy ID
   └─> Tool: FAISS index query (policy retrieval)
   └─> Process: Embed policy query, retrieve matching regulations
   └─> Output: Applicable regulations → State update

6. RISK IDENTIFICATION AGENT
   └─> Input: Extracted data + applicable regulations
   └─> Tool: Gemini 1.5 Flash (primary) OR Param-1-7B-MoE (specialized)
   └─> Process: Score compliance risk, identify violations
   └─> Output: Risk report with severity levels → State update

7. ROUTING DECISION (State-based)
   └─> IF risk_level == "HIGH" → Route to Human-in-the-Loop Agent
   └─> ELSE → Route to Audit Trail Agent

8. AUDIT TRAIL AGENT
   └─> Input: Compliance findings, risk scores
   └─> Tool: Event logger (PostgreSQL)
   └─> Process: Generate immutable audit log entry
   └─> Output: Audit log ID + timestamp
   └─> Status: compliance_check_completed

9. HUMAN-IN-THE-LOOP AGENT (if escalation)
   └─> Input: High-risk violations
   └─> Process: Flag for manual review, create dashboard
   └─> Output: Escalation ticket ID
   └─> Status: escalation_assigned

10. RETURN TO USER
    └─> Response: {"request_id": "uuid", "status": "completed", 
                    "audit_log_id": "uuid", "escalations": [...]}
```

## LangGraph Implementation Details

### State Schema

```python
from typing import TypedDict, List

class ComplianceCheckState(TypedDict):
    request_id: str
    policy_id: str
    raw_data: dict
    normalized_data: dict (optional)
    extracted_documents: List[dict] (optional)
    applicable_regulations: List[str]
    risk_findings: List[dict]
    risk_level: str  # LOW, MEDIUM, HIGH
    audit_log_id: str (optional)
    escalation_id: str (optional)
    status: str  # intake, analyzing, risk_assessment, audit_logging, completed
    error: str (optional)
    events: List[dict]
```

### State Machine Transitions

```
START
  │
  ├─> data_ingestion_node()
  │    └─> normalize_and_validate()
  │
  ├─> document_analysis_node() [conditional: has_documents]
  │    └─> extract_with_gemini_vision_or_chitrarth()
  │
  ├─> regulatory_lookup_node() [parallel]
  │    └─> rag_query_faiss_index()
  │
  ├─> risk_identification_node()
  │    └─> score_with_gemini_or_param_1_7b()
  │
  ├─> ROUTER [decision: risk_level]
  │    │
  │    ├─ CASE: HIGH RISK
  │    │   └─> human_in_loop_node()
  │    │       └─> create_escalation()
  │    │
  │    └─ CASE: MEDIUM/LOW RISK
  │        └─> audit_trail_node()
  │            └─> log_to_postgresql()
  │
  └─> END (compliance_check_completed)
```

## Tool Integrations

### Tool: `rag_query_tool.py`

Queries compliance policies using FAISS vector search.

```python
def rag_query_tool(query: str, top_k: int = 5) -> List[dict]:
    """
    Retrieves applicable regulations matching compliance query.
    
    Implementation:
    1. Embed query using sentence-transformers
    2. Search FAISS index for similar policies
    3. Return top-k matching policies with metadata
    
    Example:
    - Input: "HIPAA patient privacy requirements"
    - Output: [
        {"id": "HIPAA_001", "text": "...", "source": "45 CFR § 164.501"},
        {"id": "HIPAA_002", "text": "...", "source": "45 CFR § 164.502"}
      ]
    """
```

### Tool: `risk_scorer_tool.py`

Scores compliance violations using LLMs.

```python
def risk_scorer_tool(
    data: dict,
    regulations: List[str],
    use_param_1_7b: bool = False
) -> dict:
    """
    Identifies compliance violations and assigns risk scores.
    
    Implementation:
    1. IF use_param_1_7b AND AIKosh available:
       → Call Param-1-7B-MoE API (specialized healthcare compliance scoring)
    2. ELSE:
       → Call Gemini 1.5 Flash API (fallback)
    3. Parse response and extract violations with severity
    4. Return structured risk report
    
    Example:
    - Input: data={patient_access_log}, regulations=["HIPAA_001", "HIPAA_002"]
    - Output: {
        "violations": [
          {"id": "HIPAA_001", "description": "Unauthorized access", "severity": "HIGH"}
        ],
        "overall_risk_level": "HIGH",
        "recommendation": "escalate_to_compliance_officer"
      }
    """
```

### Tool: `document_processor_tool.py`

Extracts text and structure from scanned medical documents.

```python
def document_processor_tool(document_path: str, use_chitrarth: bool = False) -> dict:
    """
    Processes scanned medical PDFs and images using vision models.
    
    Implementation:
    1. IF use_chitrarth AND availability:
       → Call Chitrarth VLM (specialized for complex medical documents)
    2. ELSE:
       → Call Gemini 1.5 Flash Vision API
    3. Extract text, tables, entities
    4. Normalize and structure output
    
    Returns: {
      "text": "extracted_text",
      "entities": ["patient_id", "medication", "diagnosis"],
      "tables": [...],
      "confidence": 0.95
    }
    """
```

### Tool: `audit_logger_tool.py`

Logs compliance events to immutable PostgreSQL audit table.

```python
def audit_logger_tool(event: ComplianceEvent) -> str:
    """
    Creates immutable audit log entry.
    
    Implementation:
    1. Validate event structure
    2. Insert to PostgreSQL compliance_events table (no updates allowed)
    3. Return unique audit_log_id + timestamp
    4. Optional: Redact PII from logs
    
    Database Insert (immutable design):
    INSERT INTO compliance_events (
      audit_id, request_id, agent_id, event_type, 
      data_hash, timestamp, created_at
    ) VALUES (...)
    
    Note: No UPDATE or DELETE operations permitted on this table
    """
```

## Agent Definitions (from `config/agents.yaml`)

```yaml
regulatory_compliance_agent:
  name: "STELLAR - Regulatory & Compliance Agent"
  role: "Central Compliance Orchestrator"
  goal: "Monitor institutional operations against HIPAA, DPDP Act, DISHA, NABH standards"
  backstory: "Expert healthcare compliance analyst with 20+ years regulatory experience"
  tools: [rag_query_tool, risk_scorer_tool]
  model: "gemini-1.5-flash"
  
data_ingestion_agent:
  name: "Data Ingestion Agent"
  role: "Data Normalizer"
  goal: "Safely ingest and normalize institutional data from multiple sources"
  backstory: "Healthcare data integration specialist"
  tools: [data_validator_tool]
  model: "gemini-1.5-flash"

document_analysis_agent:
  name: "Document Analysis Agent"
  role: "Medical Document Processor"
  goal: "Extract actionable insights from scanned medical reports and PDFs"
  backstory: "Medical records specialist with OCR and NLP expertise"
  tools: [document_processor_tool]
  vision_models: ["gemini-1.5-flash", "chitrarth"]

risk_identification_agent:
  name: "Risk Identification Agent"
  role: "Compliance Violation Detector"
  goal: "Identify anomalies and compliance violations with high precision"
  backstory: "Healthcare audit specialist using advanced ML for risk detection"
  tools: [risk_scorer_tool]
  models: ["param-1-7b-moe", "gemini-1.5-flash"]

audit_trail_agent:
  name: "Audit Trail Agent"
  role: "Compliance Auditor"
  goal: "Generate immutable, tamper-evident compliance logs for regulatory review"
  backstory: "Healthcare compliance officer ensuring audit trail integrity"
  tools: [audit_logger_tool]
  model: "embedded"  # No LLM needed, deterministic logic

human_in_loop_agent:
  name: "Human-in-the-Loop Agent"
  role: "Compliance Officer Assistant"
  goal: "Escalate high-risk issues for manual review with full explainability"
  backstory: "AI assistant helping compliance officers make final decisions"
  tools: [escalation_notifier_tool, dashboard_generator_tool]
  model: "embedded"
```

## Model Fallback Strategy

When AIKosh services are unavailable, agents fall back to Gemini 1.5 Flash:

| Agent | Primary Model | Fallback | Criteria |
|-------|---------------|----------|----------|
| Regulatory Agent | `rag_query_tool` (deterministic) | N/A | Policy search is deterministic |
| Risk Identification Agent | Param-1-7B-MoE | Gemini 1.5 Flash | Specialized compliance scoring |
| Document Analysis Agent | Chitrarth VLM | Gemini 1.5 Flash Vision | Medical document extraction |
| Others | Gemini 1.5 Flash | N/A | Default LLM |

**Fallback Logic:**
```python
async def score_compliance_violation(data, regulations):
    try:
        return await aikosh_param_1_7b_score(data, regulations)
    except (TimeoutError, ConnectionError, APIError):
        logger.warning("AIKosh unavailable, using Gemini fallback")
        return await gemini_score_compliance(data, regulations)
```

## Data Flow: Immutable Audit Trail

All compliance events create immutable PostgreSQL log entries:

```
User Submits Compliance Check
│
├─> Agent processes check
├─> Risk findings generated
├─> Audit Trail Agent logs event:
│
│   INSERT INTO compliance_events:
│   ├─ audit_id: <UUID>
│   ├─ request_id: <UUID>  
│   ├─ agent_id: "risk_identification_agent"
│   ├─ event_type: "compliance_violation_detected"
│   ├─ data: {violation details}
│   ├─ data_hash: SHA256(data)  # Tamper detection
│   ├─ timestamp: 2026-02-12T10:30:00Z
│   ├─ created_at: CURRENT_TIMESTAMP
│   │
│   └─ NO UPDATE/DELETE EVER ALLOWED
│
└─> Audit log immutably recorded
    └─> Compliance officer retrieves unchanged
    └─> HIPAA audit trail requirement satisfied
```

## Performance Characteristics

| Component | Latency | Notes |
|-----------|---------|-------|
| Data Ingestion | 50-100ms | Validation + normalization |
| Document Analysis | 2-5 sec | Gemini Vision API call |
| Risk Scoring | 1-3 sec | Param-1-7B-MoE or Gemini |
| RAG Query | 100-200ms | FAISS index (in-memory) |
| Audit Logging | 10-50ms | PostgreSQL insert |
| **Total Compliance Check** | **3-8 sec** | End-to-end |

---

**Architecture Version:** 1.0  
**Last Updated:** February 2026
