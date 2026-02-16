-- PostgreSQL Schema Initialization for STELLAR Healthcare Compliance Tracker
-- This script creates the immutable audit logging and compliance tracking tables

-- Enable required extensions
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";
CREATE EXTENSION IF NOT EXISTS "pg_trgm";

-- Create ENUM types
CREATE TYPE compliance_status AS ENUM ('intake', 'processing', 'completed', 'failed', 'escalated');
CREATE TYPE severity_level AS ENUM ('LOW', 'MEDIUM', 'HIGH', 'CRITICAL');
CREATE TYPE event_type AS ENUM (
    'compliance_check',
    'violation_detected',
    'document_analyzed',
    'risk_scored',
    'audit_logged',
    'escalation_created'
);

-- Agents Table
CREATE TABLE agents (
    agent_id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    agent_name VARCHAR(255) NOT NULL,
    agent_type VARCHAR(100) NOT NULL,
    status VARCHAR(50) DEFAULT 'active',
    last_execution_at TIMESTAMPTZ,
    created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP
);

-- Compliance Events Table (Immutable Audit Trail)
CREATE TABLE compliance_events (
    -- Primary Key: Immutable event identifier
    audit_id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    
    -- Traceability
    request_id UUID NOT NULL,
    agent_id VARCHAR(255) NOT NULL,
    
    -- Event Metadata
    event_type event_type NOT NULL,
    severity severity_level,
    
    -- Data and Tamper Detection
    data JSONB NOT NULL,
    data_hash VARCHAR(64) NOT NULL,  -- SHA256 for tamper detection
    
    -- Timestamps (immutable record of when event occurred)
    event_timestamp TIMESTAMPTZ NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    
    -- Audit Contact
    created_by VARCHAR(255) NOT NULL,
    
    -- Indexes for fast queries
    CONSTRAINT pk_compliance_events PRIMARY KEY (audit_id)
);

-- Create indexes on compliance_events for efficient querying
CREATE INDEX idx_compliance_events_request_id ON compliance_events(request_id);
CREATE INDEX idx_compliance_events_timestamp ON compliance_events(event_timestamp);
CREATE INDEX idx_compliance_events_severity ON compliance_events(severity);
CREATE INDEX idx_compliance_events_agent_id ON compliance_events(agent_id);
CREATE INDEX idx_compliance_events_event_type ON compliance_events(event_type);

-- Compliance Violations Table
CREATE TABLE compliance_violations (
    violation_id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    audit_id UUID NOT NULL REFERENCES compliance_events(audit_id),
    
    rule_id VARCHAR(50) NOT NULL,
    description TEXT NOT NULL,
    severity severity_level NOT NULL,
    regulation_reference VARCHAR(255),
    
    created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    
    CONSTRAINT fk_audit_id FOREIGN KEY (audit_id) REFERENCES compliance_events(audit_id)
);

CREATE INDEX idx_violations_audit_id ON compliance_violations(audit_id);
CREATE INDEX idx_violations_rule_id ON compliance_violations(rule_id);
CREATE INDEX idx_violations_severity ON compliance_violations(severity);

-- Audit Logs Table (Comprehensive Reports)
CREATE TABLE audit_logs (
    audit_log_id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    
    request_id UUID NOT NULL,
    policy_id VARCHAR(50) NOT NULL,
    
    report JSONB NOT NULL,
    data_hash VARCHAR(64) NOT NULL,
    
    created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    created_by VARCHAR(255) NOT NULL
);

CREATE INDEX idx_audit_logs_request_id ON audit_logs(request_id);
CREATE INDEX idx_audit_logs_policy_id ON audit_logs(policy_id);
CREATE INDEX idx_audit_logs_created_at ON audit_logs(created_at);

-- Escalations Table (High-Risk Issues for Manual Review)
CREATE TABLE escalations (
    escalation_id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    
    request_id UUID NOT NULL,
    audit_id UUID REFERENCES compliance_events(audit_id),
    
    severity severity_level NOT NULL,
    description TEXT NOT NULL,
    
    status VARCHAR(50) DEFAULT 'pending',  -- pending, reviewing, resolved
    assigned_to VARCHAR(255),
    
    created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    resolved_at TIMESTAMPTZ,
    
    resolution_notes TEXT
);

CREATE INDEX idx_escalations_request_id ON escalations(request_id);
CREATE INDEX idx_escalations_status ON escalations(status);
CREATE INDEX idx_escalations_severity ON escalations(severity);
CREATE INDEX idx_escalations_created_at ON escalations(created_at);

-- Policies Table (for RAG indexing)
CREATE TABLE policies (
    policy_id VARCHAR(50) PRIMARY KEY,
    
    name VARCHAR(255) NOT NULL,
    category VARCHAR(100) NOT NULL,
    regulation_reference VARCHAR(255) NOT NULL,
    
    description TEXT,
    full_text TEXT,
    
    embedding VECTOR(384),  -- For similarity search (requires pgvector extension)
    
    jurisdiction VARCHAR(50),  -- e.g., "USA", "INDIA"
    
    created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_policies_category ON policies(category);
CREATE INDEX idx_policies_jurisdiction ON policies(jurisdiction);

-- Compliance Rules Table
CREATE TABLE compliance_rules (
    rule_id VARCHAR(50) PRIMARY KEY,
    
    name VARCHAR(255) NOT NULL,
    policy_id VARCHAR(50) REFERENCES policies(policy_id),
    
    description TEXT,
    detection_pattern TEXT,
    
    severity_default severity_level,
    escalation_threshold severity_level,
    
    created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP
);

-- View for Compliance Officers (with PII Redaction)
CREATE VIEW compliance_audit_log_redacted AS
SELECT 
    audit_id,
    request_id,
    agent_id,
    event_type,
    severity,
    CASE 
        WHEN data ? 'patient_id' THEN jsonb_set(data, '{patient_id}', '"***REDACTED***')
        ELSE data
    END as data_redacted,
    event_timestamp,
    created_at
FROM compliance_events
ORDER BY event_timestamp DESC;

-- Role-based Access Control (Read-only for audit logs)
CREATE ROLE stellar_auditor;
GRANT SELECT ON compliance_events TO stellar_auditor;
GRANT SELECT ON audit_logs TO stellar_auditor;
GRANT SELECT ON escalations TO stellar_auditor;
GRANT SELECT ON compliance_audit_log_redacted TO stellar_auditor;

-- Notes on Immutability:
-- 1. No UPDATE or DELETE operations are ever permitted on compliance_events table
-- 2. This is enforced at the APPLICATION LAYER (not database triggers)
-- 3. All audit data is inserted once, immutably
-- 4. Retention: 7 years per HIPAA requirements (can be automated with archival)
-- 5. Tamper detection: data_hash allows verification that records haven't been modified

-- Retention Policy (Optional - uncomment to enable automatic archival)
-- CREATE TABLE compliance_events_archive LIKE compliance_events;
-- This would move events older than 7 years to archive storage
