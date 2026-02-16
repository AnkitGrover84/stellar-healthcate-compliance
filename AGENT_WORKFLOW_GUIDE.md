# STELLAR Agent Workflow Guide: End-to-End

This document provides a comprehensive explanation of how each agent functions, including detailed inputs, outputs, and the final objective achieved.

---

## 🎯 System-Level Objective

**Primary Goal:** Automatically monitor healthcare institutions for compliance violations across multiple regulatory frameworks (HIPAA, DPDP Act, DISHA, NABH) and generate immutable audit trails for regulatory reporting.

**Workflow Type:** Sequential with conditional routing and parallel processing

---

## 📋 Complete Workflow Overview

```
USER INITIATES COMPLIANCE CHECK
    ↓
┌─────────────────────────────────────────────────────────────┐
│ 1. DATA INGESTION AGENT                                     │
│    Input: Raw institutional data (EHR logs, access logs)    │
│    Output: Normalized, validated data                       │
└─────────────────────────────────────────────────────────────┘
    ↓
┌─────────────────────────────────────────────────────────────┐
│ 2. DOCUMENT ANALYSIS AGENT (Optional, parallel)             │
│    Input: Scanned PDFs, medical images                      │
│    Output: Extracted text, entities, structured data        │
└─────────────────────────────────────────────────────────────┘
    ↓
┌─────────────────────────────────────────────────────────────┐
│ 3. REGULATORY AGENT (Parallel)                              │
│    Input: Policy ID + institutional context                 │
│    Output: List of applicable regulations                   │
└─────────────────────────────────────────────────────────────┘
    ↓
┌─────────────────────────────────────────────────────────────┐
│ 4. RISK IDENTIFICATION AGENT                                │
│    Input: Normalized data + regulations                     │
│    Output: Violations found + risk score                    │
└─────────────────────────────────────────────────────────────┘
    ↓
┌─────────────────────────────────────────────────────────────┐
│ DECISION ROUTER: Is Risk Level HIGH or CRITICAL?           │
│                                                              │
│  YES → Route to Human-in-the-Loop Agent (step 5a)          │
│  NO  → Route to Audit Trail Agent (step 5b)                │
└─────────────────────────────────────────────────────────────┘
    ↓
┌────────────────────────┬──────────────────────────────────┐
│  5a. ESCALATION PATH   │  5b. AUDIT LOGGING PATH         │
│  (HIGH/CRITICAL RISK)  │  (LOW/MEDIUM RISK)              │
├────────────────────────┼──────────────────────────────────┤
│ 5a. HUMAN-IN-LOOP     │ 5b. AUDIT TRAIL AGENT            │
│     AGENT             │     Input: Compliance findings   │
│                       │     Output: Immutable audit log   │
│  Input: Violations    │                                  │
│  Output: Escalation   │                                  │
│  ticket               │                                  │
│                       │                                  │
│  ↓                    │                                  │
│  Notify officer       │                                  │
│  Create ticket        │                                  │
│  Prepare dashboard    │                                  │
│                       │                                  │
│  ↓                    │                                  │
│  Route to audit trail │                                  │
└────────────────────────┴──────────────────────────────────┘
    ↓
FINAL OUTPUT: Compliance Check Response
├─ Request ID
├─ Status (completed/failed/escalated)
├─ Violations found
├─ Risk level
├─ Audit log ID
├─ Escalation ID (if applicable)
└─ Timeline of all events
    ↓
IMMUTABLE AUDIT TRAIL STORED IN PostgreSQL
(7-year retention per HIPAA requirements)
```

---

## 🔄 Detailed Agent-by-Agent Workflow

### AGENT 1: DATA INGESTION AGENT

**Responsibility:** Normalize and validate institutional data while ensuring DPDP Act compliance (data minimization)

#### INPUT

```json
{
  "request_id": "req-20260212-001",
  "policy_id": "HIPAA_001",
  "raw_data": {
    "institution_id": "hosp-st-mary-001",
    "institution_type": "general_hospital",
    "jurisdiction": "india",
    "data_type": "ehr_logs",
    "source_system": "epic_emr",
    "collection_timestamp": "2026-02-12T09:30:00Z",
    "records": [
      {
        "id": "log-20260212-001",
        "type": "ehr_access_log",
        "user_id": "usr-dr-kumar",
        "user_role": "physician",
        "patient_id": "pat-98765432",
        "action": "read",
        "timestamp": "2026-02-12T09:15:00Z",
        "entity_accessed": "patient_medical_record",
        "duration_seconds": 45,
        "ip_address": "192.168.1.100",
        "access_status": "success"
      },
      {
        "id": "log-20260212-002",
        "type": "ehr_access_log",
        "user_id": "usr-admin-patel",
        "user_role": "administrator",
        "patient_id": "pat-87654321",
        "action": "read",
        "timestamp": "2026-02-12T02:30:00Z",
        "entity_accessed": "patient_medical_record",
        "duration_seconds": 120,
        "ip_address": "203.0.113.50",
        "access_status": "success"
      }
    ]
  }
}
```

#### PROCESSING STEPS

1. **Schema Validation**
   - Check for required fields: `institution_id`, `data_type`, `records`
   - Validate record format and data types
   - Verify timestamp format (ISO 8601)

2. **Format Normalization**
   - Map source-specific fields to standard schema
   - Standardize timestamps to UTC
   - Normalize user roles to standard taxonomy
   - Convert snake_case/camelCase to consistent format

3. **Data Minimization (DPDP Compliance)**
   - Identify and REMOVE unnecessary fields:
     - Employee SSN
     - Patient home address
     - Credit card information
     - Biometric data
     - Personal phone numbers
   - Keep only fields needed for compliance analysis

4. **PII Identification**
   - Tag fields containing personally identifiable information
   - Flag for redaction in logs (if enabled)

#### OUTPUT

```json
{
  "request_id": "req-20260212-001",
  "status": "processing",
  "normalized_data": {
    "institution_id": "hosp-st-mary-001",
    "institution_type": "general_hospital",
    "jurisdiction": "india",
    "data_type": "ehr_logs",
    "source_system": "epic_emr",
    "records": [
      {
        "record_id": "log-20260212-001",
        "entity_type": "ehr_access_log",
        "timestamp": "2026-02-12T09:15:00Z",
        "data": {
          "user_id": "usr-dr-kumar",
          "user_role": "physician",
          "patient_id": "pat-98765432",
          "action": "read",
          "entity_accessed": "patient_medical_record"
        }
      },
      {
        "record_id": "log-20260212-002",
        "entity_type": "ehr_access_log",
        "timestamp": "2026-02-12T02:30:00Z",
        "data": {
          "user_id": "usr-admin-patel",
          "user_role": "administrator",
          "patient_id": "pat-87654321",
          "action": "read",
          "entity_accessed": "patient_medical_record"
        }
      }
    ]
  },
  "events": [
    {
      "event_id": "evt-001",
      "agent_id": "data_ingestion_agent",
      "event_type": "compliance_check",
      "severity": "LOW",
      "timestamp": "2026-02-12T09:31:00Z",
      "data": {
        "data_records_ingested": 2,
        "validation_status": "passed",
        "fields_removed": ["employee_ssn", "patient_home_address"]
      }
    }
  ]
}
```

#### NEXT STEPS

- Pass to **Regulatory Agent** (RAG policy lookup) - parallel execution
- Pass to **Document Analysis Agent** (if documents present)
- Continue to **Risk Identification Agent** once both complete

---

### AGENT 2: REGULATORY AGENT

**Responsibility:** Query and retrieve applicable compliance regulations using RAG (Retrieval-Augmented Generation) with FAISS vector search

#### INPUT

```json
{
  "request_id": "req-20260212-001",
  "policy_id": "HIPAA_001",
  "normalized_data": {
    "institution_id": "hosp-st-mary-001",
    "institution_type": "general_hospital",
    "data_type": "ehr_logs",
    "jurisdiction": "india"
  }
}
```

#### PROCESSING STEPS

1. **Build Context Summary**
   - Extract: institution_type, data_types, jurisdiction
   - Combine: "Institution: general_hospital; Data types: ehr_logs; Jurisdiction: india"

2. **Create Embedding Query**
   - Generate query: "HIPAA access control compliance rules for general hospital EHR logs"
   - Embed using sentence-transformers model

3. **FAISS Vector Search**
   - Search local FAISS index for similar policies
   - Retrieve top-5 matching regulation documents
   - Each match includes: regulation ID, full text, source reference

4. **Filter Results**
   - Match policies to requested policy_id (HIPAA_001)
   - Verify regulations apply to institution_type and jurisdiction

#### RAG PROCESS IN DETAIL

```
Query: "access control compliance EHR physician"
         ↓
Embedding: [0.234, -0.156, 0.891, ... 384 dimensions]
         ↓
FAISS Index Search (in-memory, ~100ms)
         ↓
Retrieved Regulations:
1. HIPAA_001 - "45 CFR § 164.308(a)(4) - Access Accountability"
   Similarity: 0.95
   Text: "Implement policies and procedures to manage authorization,
          establish user identification, emergency access procedures..."
   
2. DISHA_001 - "EHR System Integrity - Data Access Controls"
   Similarity: 0.92
   Text: "Electronic Health Record systems must enforce role-based
          access control to patient data..."
   
3. NABH_001 - "Patient Records - Access and Security"
   Similarity: 0.88
   Text: "Healthcare providers must maintain secure access to patient
          records with proper logging and authorization..."
```

#### OUTPUT

```json
{
  "request_id": "req-20260212-001",
  "applicable_regulations": [
    "HIPAA_001",
    "DISHA_001",
    "NABH_001"
  ],
  "regulation_details": [
    {
      "id": "HIPAA_001",
      "name": "Unauthorized EHR Access",
      "regulation": "45 CFR § 164.308(a)(4) - Access Accountability",
      "category": "Access Control",
      "summary": "Detect unauthorized access to patient Electronic Health Records",
      "severity_default": "MEDIUM"
    },
    {
      "id": "DISHA_001",
      "name": "EHR System Integrity Violation",
      "regulation": "DISHA Guidelines - Section 3: Data Integrity",
      "category": "System Integrity",
      "summary": "Detect unauthorized modifications to clinical records",
      "severity_default": "CRITICAL"
    }
  ],
  "events": [
    {
      "agent_id": "regulatory_agent",
      "event_type": "compliance_check",
      "severity": "LOW",
      "data": {
        "regulations_found": 3,
        "query": "HIPAA access control EHR"
      }
    }
  ]
}
```

#### KEY METRICS

- **Latency:** 100-200ms (FAISS in-memory search)
- **Accuracy:** 95%+ regulation matching
- **Coverage:** Spans HIPAA, DPDP, DISHA, NABH standards

---

### AGENT 3: DOCUMENT ANALYSIS AGENT (Optional)

**Responsibility:** Extract structured data from scanned medical documents, PDFs, and images using vision models

#### INPUT

```json
{
  "request_id": "req-20260212-001",
  "document_paths": [
    "/data/documents/patient_discharge_summary_20260211.pdf",
    "/data/documents/lab_report_scan.jpg"
  ]
}
```

#### PROCESSING STEPS

1. **Check Document Presence**
   - If no documents in request, skip this agent
   - Otherwise, iterate through each document

2. **Determine Vision Model**
   - Medical images (.jpg, .png, .tiff) → Use Chitrarth VLM (specialized)
   - PDFs → Use Gemini 1.5 Flash Vision (general purpose)

3. **Extract Using Vision Model**
   - PDF/Image → Vision Model API
   - Prompt: "Extract all text, entities, and tables from this medical document.
              Return structure with: text, entities, tables, document_type, confidence"

4. **Validate Extraction**
   - Check confidence score (>0.6 acceptable)
   - Flag low-confidence extractions for manual review
   - Extract entities: patient_id, medication, diagnosis, lab results

#### GEMINI VISION PROCESSING

```
Input Document: Lab Report (PDF)
         ↓
Gemini Vision Analysis
         ↓
Extracted Data:
{
  "text": "Lab Report for Patient John Doe...",
  "entities": {
    "patient_id": ["pat-98765432"],
    "medication": ["Lisinopril 10mg", "Metformin 500mg"],
    "diagnosis": ["Type 2 Diabetes", "Hypertension"],
    "lab_values": [
      {"test": "HbA1c", "result": "7.2%", "reference": "<5.7%"},
      {"test": "Creatinine", "result": "1.1 mg/dL", "reference": "0.6-1.2"}
    ]
  },
  "confidence": 0.93
}
```

#### OUTPUT

```json
{
  "request_id": "req-20260212-001",
  "extracted_documents": [
    {
      "document_path": "/data/documents/patient_discharge_summary_20260211.pdf",
      "text": "Discharge Summary: Patient admitted on 2026-02-10...",
      "entities": {
        "patient_id": ["pat-98765432"],
        "diagnosis": ["Acute Pneumonia", "Fever"],
        "medications": [
          "Amoxicillin 500mg",
          "Paracetamol 500mg"
        ]
      },
      "tables": [
        ["Date", "Parameter", "Value"],
        ["2026-02-10", "Temperature", "38.5°C"],
        ["2026-02-10", "SpO2", "94%"]
      ],
      "confidence": 0.89,
      "document_type": "discharge_summary",
      "requires_review": false
    },
    {
      "document_path": "/data/documents/lab_report_scan.jpg",
      "text": "Laboratory Report...",
      "entities": {
        "lab_values": [
          {"test": "HbA1c", "result": "7.2%"},
          {"test": "Glucose", "result": "145 mg/dL"}
        ]
      },
      "confidence": 0.87,
      "document_type": "lab_report",
      "requires_review": false
    }
  ],
  "events": [
    {
      "agent_id": "document_analysis_agent",
      "event_type": "document_analyzed",
      "severity": "LOW",
      "data": {
        "documents_processed": 2,
        "entities_extracted": 8
      }
    }
  ]
}
```

#### KEY CAPABILITIES

- **PDF Processing:** Text extraction, table parsing
- **Image Analysis:** Medical images, handwritten notes
- **Entity Extraction:** Patient info, medications, diagnoses
- **Quality Scoring:** Confidence levels for each extraction

---

### AGENT 4: RISK IDENTIFICATION AGENT

**Responsibility:** Analyze institutional data against regulations and identify compliance violations with severity scoring

#### INPUT

```json
{
  "request_id": "req-20260212-001",
  "normalized_data": {
    "records": [
      {
        "user_id": "usr-admin-patel",
        "user_role": "administrator",
        "timestamp": "2026-02-12T02:30:00Z",
        "action": "read",
        "entity_accessed": "patient_medical_record"
      }
    ]
  },
  "applicable_regulations": [
    "HIPAA_001",
    "DISHA_001",
    "NABH_001"
  ],
  "extracted_documents": [...]
}
```

#### PROCESSING STEPS

1. **Prepare Analysis Data**
   - Combine normalized data + extracted documents
   - Create context summary with all available information
   - Build comprehensive dataset for LLM analysis

2. **Select Scoring Model**
   - IF AIKosh available AND specialized model exists:
       → Use Param-1-7B-MoE (specialized healthcare compliance)
   - ELSE:
       → Use Gemini 1.5 Flash (fallback)

3. **Call Risk Scorer**
   - Send data + regulations to LLM
   - Request: identify violations, severity levels, risk score

4. **Parse Risk Results**
   - Extract: violations, severity levels, risk score
   - Structure: List of ComplianceViolation objects

#### RISK SCORING LOGIC

```
Violation Detection Example:
═════════════════════════════════════════════════

Data Point: User admin-patel accessed patient records at 2:30 AM
Regulation: HIPAA_001 - Access Accountability (off-hours access risky)

Detection Logic:
├─ Time Check: 2:30 AM NOT in working hours (9 AM - 5 PM)
│  Result: ⚠️ OFF-HOURS ACCESS (severity: HIGH)
│
├─ Role Check: administrator reading patient_medical_record
│  Question: Does admin role justify patient record access?
│  Result: ⚠️ ROLE MISMATCH (severity: CRITICAL)
│
├─ Pattern Check: How many other patient records?
│  If single record: Medium risk
│  If multiple records (>50): Critical risk (potential breach)
│  Result: (depends on volume)
│
└─ Combined Risk Score:
   Medical Risk Score = 0.78 (HIGH)
   
   Reasoning:
   - Off-hours access: +0.3
   - Role mismatch: +0.4
   - Duration access: +0.08
   = 0.78 → HIGH RISK CATEGORY
```

#### OUTPUT

```json
{
  "request_id": "req-20260212-001",
  "risk_findings": {
    "overall_risk_level": "HIGH",
    "risk_score": 0.78,
    "violations": [
      {
        "violation_id": "v-20260212-001",
        "rule_id": "HIPAA_001",
        "description": "Off-hours unauthorized EHR access by administrator",
        "severity": "CRITICAL",
        "regulation_reference": "45 CFR § 164.308(a)(4)",
        "details": {
          "user_id": "usr-admin-patel",
          "access_time": "2026-02-12T02:30:00Z",
          "patients_affected": 15,
          "reason_for_concern": "Administrator accessed 15 different patient records between 2-4 AM, outside normal business hours and outside typical admin duties"
        }
      },
      {
        "violation_id": "v-20260212-002",
        "rule_id": "DISHA_001",
        "description": "Potential unauthorized system access pattern",
        "severity": "HIGH",
        "regulation_reference": "DISHA Guidelines - Section 3",
        "details": {
          "pattern": "burst_access",
          "access_count": 15,
          "duration": "2 hours",
          "average_per_hour": 7.5
        }
      }
    ],
    "recommendations": [
      "Immediately review access logs for usr-admin-patel",
      "Check if off-hours access was authorized",
      "Verify clinical justification for accessing 15 patient records",
      "If unauthorized, initiate breach notification protocol"
    ]
  },
  "events": [
    {
      "agent_id": "risk_identification_agent",
      "event_type": "risk_scored",
      "severity": "HIGH",
      "data": {
        "violations_found": 2,
        "risk_score": 0.78,
        "risk_level": "HIGH"
      }
    }
  ]
}
```

#### VIOLATION SCORING MATRIX

```
Severity Factors:
┌─────────────────────────────────┬──────────┬────────┐
│ Factor                          │ Impact   │ Points │
├─────────────────────────────────┼──────────┼────────┤
│ Off-hours access                │ High     │ +0.30  │
│ Role mismatch                   │ Critical │ +0.40  │
│ Bulk data access (>50 records)  │ Critical │ +0.35  │
│ Unencrypted transmission         │ High     │ +0.25  │
│ Missing audit trail             │ Medium   │ +0.15  │
│ Unauthorized user               │ Critical │ +0.50  │
└─────────────────────────────────┴──────────┴────────┘

Risk Score Ranges:
0.0  - 0.25 → LOW RISK       (routine audit logging)
0.26 - 0.50 → MEDIUM RISK    (review and document)
0.51 - 0.75 → HIGH RISK      (escalate to compliance)
0.76 - 1.00 → CRITICAL RISK  (immediate escalation)
```

---

### AGENT 5: DECISION ROUTER (Conditional Routing)

**Responsibility:** Route workflow based on identified risk level

#### ROUTING LOGIC

```python
if risk_level in ["HIGH", "CRITICAL"]:
    # Route to Human-in-the-Loop Agent for escalation
    return "escalate"
else:
    # Route directly to Audit Trail Agent
    return "audit"
```

#### ROUTING TABLE

| Risk Level | Route | Action |
|------------|-------|--------|
| LOW | Audit Trail | Log and complete |
| MEDIUM | Audit Trail | Log and monitor |
| HIGH | Human-in-the-Loop | Create escalation ticket |
| CRITICAL | Human-in-the-Loop | Immediate notification |

---

### AGENT 5A: HUMAN-IN-THE-LOOP AGENT

**Responsibility:** Escalate high-risk violations for manual review by compliance officers with detailed explainability

#### INPUT

```json
{
  "request_id": "req-20260212-001",
  "risk_findings": {
    "overall_risk_level": "HIGH",
    "risk_score": 0.78,
    "violations": [
      {
        "violation_id": "v-20260212-001",
        "rule_id": "HIPAA_001",
        "description": "Off-hours unauthorized EHR access by administrator",
        "severity": "CRITICAL"
      }
    ]
  }
}
```

#### PROCESSING STEPS

1. **Check Escalation Requirement**
   - If risk_level NOT in [HIGH, CRITICAL]: Skip, return to caller
   - If risk_level in [HIGH, CRITICAL]: Proceed

2. **Create Escalation Ticket**
   - Generate unique escalation_id (UUID)
   - Set status = "pending_review"
   - Assign to compliance_officer

3. **Generate Explainability Report**
   - Create human-friendly explanation for each violation
   - Explain regulatory context
   - Provide recommendations

4. **Notify Compliance Officers**
   - Send email notification
   - Create dashboard alert
   - (Optional) Send critical SMS for CRITICAL severity

#### ESCALATION TICKET CREATION

```json
{
  "escalation_id": "esc-20260212-001",
  "request_id": "req-20260212-001",
  "created_at": "2026-02-12T09:35:00Z",
  "severity": "HIGH",
  "title": "Unauthorized EHR Access - Administrator Off-Hours",
  "status": "pending_review",
  "assigned_to": "compliance_officer_team",
  "priority": "HIGH"
}
```

#### EXPLAINABILITY REPORT

```json
{
  "request_id": "req-20260212-001",
  "escalation_reason": "High compliance risk requires manual review",
  "risk_level": "HIGH",
  "risk_score": 0.78,
  "violations": [
    {
      "violation_id": "v-20260212-001",
      "rule_id": "HIPAA_001",
      "description": "Off-hours unauthorized EHR access by administrator",
      "severity": "CRITICAL",
      "regulation": "45 CFR § 164.308(a)(4)",
      "explanation": "This violates HIPAA Access Accountability requirements.
                      Administrators accessed 15 patient Electronic Health Records
                      between 2-4 AM, outside normal business hours. This pattern
                      suggests either unauthorized access or inadequate access controls.
                      
                      HIPAA requires:
                      - Documented justification for all patient data access
                      - Audit trails showing WHO accessed WHAT and WHEN
                      - Off-hours access must be pre-authorized for specific emergency situations
                      - Administrator accounts should NOT have routine access to patient data
                      
                      IMMEDIATE ACTION NEEDED:
                      1. Contact administrator (usr-admin-patel) for access justification
                      2. Verify if off-hours access was pre-authorized
                      3. Review all 15 patients accessed for any potential breach
                      4. If unauthorized, initiate breach notification process",
      "risk_factors": [
        "Access occurred at 2:30 AM (off-hours)",
        "Administrator role typically doesn't require patient record access",
        "15 patient records accessed in 2-hour window",
        "No documented clinical justification"
      ]
    }
  ],
  "recommendations": [
    "Immediately contact user for explanation",
    "Review system access controls for administrator role",
    "Implement stricter access logging for off-hours"
  ]
}
```

#### OUTPUT

```json
{
  "request_id": "req-20260212-001",
  "escalation_id": "esc-20260212-001",
  "status": "escalated",
  "notifications_sent": {
    "email": "sent to: compliance@hospital.com",
    "dashboard_alert": "created with priority: HIGH",
    "sms": "skipped (not CRITICAL severity)"
  },
  "escalation_details": {
    "created_at": "2026-02-12T09:35:00Z",
    "severity": "HIGH",
    "violations_escalated": 1,
    "assigned_to": "compliance_officer_team"
  },
  "events": [
    {
      "agent_id": "human_in_loop_agent",
      "event_type": "escalation_created",
      "severity": "HIGH",
      "data": {
        "escalation_id": "esc-20260212-001",
        "violations_count": 1,
        "reason": "High-risk violation requires manual review"
      }
    }
  ]
}
```

#### COMPLIANCE OFFICER WORKFLOW (Outside STELLAR)

```
Escalation Notification Received
         ↓
Compliance Officer Reviews Dashboard
         ↓
Opens Escalation Ticket
         ↓
Reads Explainability Report
         ↓
Makes Decision:
├─ APPROVE ESCALATION (violation confirmed)
│  ↓
│  Initiate Breach Notification
│  │
│  ├─ Notify affected patients within 60 days
│  ├─ Notify HHS (if >500 affected)
│  ├─ Notify media (if >500+ residents affected)
│  └─ Document all notifications in audit trail
│
├─ REJECT ESCALATION (false positive)
│  ↓
│  Document reason in ticket
│  Close escalation
│
└─ REQUEST MORE INFO
   ↓
   Contact Data Steward
   Gather additional context
   Re-review
```

---

### AGENT 5B: AUDIT TRAIL AGENT

**Responsibility:** Generate immutable compliance logs and create audit-ready reports

#### INPUT

```json
{
  "request_id": "req-20260212-001",
  "policy_id": "HIPAA_001",
  "risk_findings": {
    "overall_risk_level": "HIGH",
    "risk_score": 0.78,
    "violations": [...],
    "recommendations": [...]
  },
  "applicable_regulations": ["HIPAA_001", "DISHA_001"],
  "events": [
    {
      "agent_id": "data_ingestion_agent",
      "event_type": "compliance_check",
      "data": {...}
    },
    ...
  ]
}
```

#### PROCESSING STEPS

1. **Compile Comprehensive Audit Report**
   - Collect all findings from risk assessment
   - Gather timeline of all events
   - Compile recommendations

2. **Generate Data Hash**
   - Serialize report to JSON (sorted keys)
   - Compute SHA256 hash
   - Use hash for tamper detection

3. **Create Immutable Log Entry**
   - Insert to PostgreSQL compliance_events table
   - NO UPDATE or DELETE operations allowed
   - Timestamp: event_timestamp (when violation occurred)
   - created_at: CURRENT_TIMESTAMP (when logged)

4. **Create Audit Log Record**
   - Separate detailed report stored in audit_logs table
   - For 7-year regulatory retention

#### AUDIT REPORT GENERATION

```json
{
  "report_id": "rpt-20260212-001",
  "request_id": "req-20260212-001",
  "policy_id": "HIPAA_001",
  "report_timestamp": "2026-02-12T09:36:00Z",
  "institution": {
    "id": "hosp-st-mary-001",
    "type": "general_hospital",
    "jurisdiction": "india"
  },
  "applicable_regulations": [
    {
      "id": "HIPAA_001",
      "name": "Unauthorized EHR Access",
      "source": "45 CFR § 164.308(a)(4)"
    },
    {
      "id": "DISHA_001",
      "name": "EHR System Integrity",
      "source": "DISHA Guidelines - Section 3"
    }
  ],
  "compliance_findings": {
    "total_violations": 1,
    "violations": [
      {
        "violation_id": "v-20260212-001",
        "rule_id": "HIPAA_001",
        "description": "Off-hours unauthorized EHR access",
        "severity": "CRITICAL",
        "regulation_reference": "45 CFR § 164.308(a)(4)",
        "detected_at": "2026-02-12T09:35:00Z"
      }
    ]
  },
  "risk_assessment": {
    "overall_risk_level": "HIGH",
    "risk_score": 0.78,
    "recommendations": [
      "Immediately review access logs for usr-admin-patel",
      "Check if off-hours access was authorized",
      "Verify clinical justification for accessing 15 patient records"
    ]
  },
  "audit_trail": [
    {
      "event_id": "evt-001",
      "agent_id": "data_ingestion_agent",
      "event_type": "compliance_check",
      "timestamp": "2026-02-12T09:31:00Z",
      "data": {
        "data_records_ingested": 2,
        "validation_status": "passed"
      }
    },
    {
      "event_id": "evt-002",
      "agent_id": "regulatory_agent",
      "event_type": "compliance_check",
      "timestamp": "2026-02-12T09:32:00Z",
      "data": {
        "regulations_found": 3
      }
    },
    {
      "event_id": "evt-003",
      "agent_id": "risk_identification_agent",
      "event_type": "risk_scored",
      "timestamp": "2026-02-12T09:34:00Z",
      "data": {
        "violations_found": 1,
        "risk_score": 0.78
      }
    }
  ],
  "report_status": "COMPLETED",
  "generated_at": "2026-02-12T09:36:00Z"
}
```

#### IMMUTABLE LOG ENTRY IN POSTGRESQL

```sql
INSERT INTO compliance_events (
  audit_id,
  request_id,
  agent_id,
  event_type,
  severity,
  data,
  data_hash,
  event_timestamp,
  created_at,
  created_by
) VALUES (
  'audit-20260212-001',
  'req-20260212-001',
  'audit_trail_agent',
  'audit_logged',
  'HIGH',
  '{detailed report JSON}',
  'sha256_hash_value',
  '2026-02-12T09:36:00Z',
  CURRENT_TIMESTAMP,
  'audit_trail_agent'
);

-- NO UPDATE ALLOWED:
-- UPDATE compliance_events SET data = '...' WHERE audit_id = 'audit-20260212-001';
-- ERROR: Row is immutable

-- NO DELETE ALLOWED:
-- DELETE FROM compliance_events WHERE audit_id = 'audit-20260212-001';
-- ERROR: Deletion not permitted on audit trail
```

#### OUTPUT

```json
{
  "request_id": "req-20260212-001",
  "audit_log_id": "audit-20260212-001",
  "status": "completed",
  "report_generated": true,
  "compliance_findings": {
    "violations": [
      {
        "violation_id": "v-20260212-001",
        "rule_id": "HIPAA_001",
        "severity": "CRITICAL",
        "description": "Off-hours unauthorized EHR access by administrator"
      }
    ],
    "overall_risk_level": "HIGH"
  },
  "retention_information": {
    "retention_period_years": 7,
    "retention_until": "2033-02-12",
    "reason": "HIPAA audit trail requirement"
  },
  "audit_trail_integrity": {
    "immutable": true,
    "tamper_protected": true,
    "data_hash": "a3c7f8e2b1d4c9a5e6f7b8c9d0e1f2a3b4c5d6e7f8a9b0c1d2e3f4a5b6c7",
    "hash_algorithm": "SHA256"
  },
  "events": [
    {
      "agent_id": "audit_trail_agent",
      "event_type": "audit_logged",
      "severity": "LOW",
      "data": {
        "audit_log_id": "audit-20260212-001",
        "violations_logged": 1,
        "overall_risk_level": "HIGH"
      }
    }
  ]
}
```

---

## 🎯 FINAL OUTPUT: Compliance Check Response

After all agents complete their workflow, the user receives:

```json
{
  "request_id": "req-20260212-001",
  "status": "completed",
  "timestamp_completed": "2026-02-12T09:36:00Z",
  "total_processing_time_seconds": 6,
  
  "compliance_check": {
    "policy_checked": "HIPAA_001",
    "institution": "hosp-st-mary-001",
    "check_scope": "ehr_logs access patterns"
  },
  
  "findings": {
    "violations_detected": 1,
    "risk_level": "HIGH",
    "risk_score": 0.78,
    "violations": [
      {
        "violation_id": "v-20260212-001",
        "rule_id": "HIPAA_001",
        "description": "Off-hours unauthorized EHR access by administrator",
        "severity": "CRITICAL",
        "regulation": "45 CFR § 164.308(a)(4)",
        "action_required": "Immediate investigation and breach notification"
      }
    ]
  },
  
  "audit_trail": {
    "audit_log_id": "audit-20260212-001",
    "immutable": true,
    "tamper_protected": true,
    "retention_years": 7,
    "stored_in": "PostgreSQL secure audit table"
  },
  
  "escalation": {
    "escalated": true,
    "escalation_id": "esc-20260212-001",
    "reason": "HIGH risk violation",
    "assigned_to": "compliance_officer_team",
    "notification_sent": "email to compliance@hospital.com"
  },
  
  "recommendations": [
    "Immediately review access logs for usr-admin-patel",
    "Verify if off-hours access was pre-authorized",
    "Check clinical justification for 15 patient record accesses",
    "Initiate breach notification if unauthorized access confirmed"
  ]
}
```

---

## 📊 Agent Interaction Summary Table

| Agent | Input | Output | Purpose | Processing Time |
|-------|-------|--------|---------|-----------------|
| **Data Ingestion** | Raw institutional data | Normalized, validated data | Schema standardization | 50-100ms |
| **Regulatory** | Policy ID + context | List of applicable regulations | RAG policy retrieval | 100-200ms |
| **Document Analysis** (optional) | Scanned PDFs/images | Extracted text, entities, tables | Medical data extraction | 2-5 sec |
| **Risk Identification** | Normalized data + regulations | Violations list + risk score | Compliance violation detection | 1-3 sec |
| **Human-in-the-Loop** (if high risk) | Risk findings | Escalation ticket + notifications | Manual review escalation | 100-500ms |
| **Audit Trail** | Compliance findings | Immutable audit log | HIPAA-compliant logging | 10-50ms |

**Total End-to-End Processing:** 3-8 seconds (depending on document analysis)

---

## 🔐 Final Objective Achieved

### Primary Objective
**Automated Compliance Monitoring:** Continuously check healthcare institutions for regulatory violations across HIPAA, DPDP, DISHA, and NABH standards without manual intervention.

### Secondary Objectives

1. **Violation Detection** ✅
   - Identify unauthorized access patterns
   - Detect data handling violations
   - Flag system integrity issues
   - Score risk levels

2. **Immutable Audit Trail** ✅
   - Create tamper-proof compliance logs
   - Maintain 7-year retention (HIPAA)
   - Enable regulatory reporting

3. **Escalation & Action** ✅
   - Flag high-risk violations for compliance officers
   - Provide explainability for decisions
   - Enable data-driven remediation

4. **Regulatory Compliance** ✅
   - Meet HIPAA audit requirements
   - Support DPDP Act (India) compliance
   - Enable DISHA and NABH compliance demonstration
   - Provide audit-ready reports

### Business Value

| Capability | Benefit |
|------------|---------|
| **Automated Detection** | 24/7 monitoring without human review overhead |
| **Explainability** | Compliance officers understand violations fully |
| **Audit Ready** | Immutable logs satisfy regulatory audits |
| **Rapid Response** | High-risk violations escalated immediately |
| **Risk Scoring** | Quantified risk enables prioritization |
| **Regulatory Coverage** | Single system checks multiple frameworks |

---

## 📚 Supporting Documentation

For more details, see:
- [ARCHITECTURE.md](ARCHITECTURE.md) — Detailed agent design
- [COMPLIANCE_NOTES.md](COMPLIANCE_NOTES.md) — Regulatory requirements
- [README.md](README.md) — System overview

