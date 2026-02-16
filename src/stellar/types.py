"""Core types and schemas for STELLAR compliance system"""

from typing import List, Optional, Dict, Any
from datetime import datetime
from pydantic import BaseModel, Field
from enum import Enum


class SeverityLevel(str, Enum):
    """Compliance violation severity levels"""
    LOW = "LOW"
    MEDIUM = "MEDIUM"
    HIGH = "HIGH"
    CRITICAL = "CRITICAL"


class EventType(str, Enum):
    """Types of compliance events"""
    COMPLIANCE_CHECK = "compliance_check"
    VIOLATION_DETECTED = "violation_detected"
    DOCUMENT_ANALYZED = "document_analyzed"
    RISK_SCORED = "risk_scored"
    AUDIT_LOGGED = "audit_logged"
    ESCALATION_CREATED = "escalation_created"


class AgentStatus(str, Enum):
    """Agent execution status"""
    INTAKE = "intake"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"
    ESCALATED = "escalated"


class ComplianceViolation(BaseModel):
    """Represents a compliance violation"""
    violation_id: str
    rule_id: str
    description: str
    severity: SeverityLevel
    regulation_reference: str
    timestamp: datetime = Field(default_factory=datetime.utcnow)


class ComplianceEvent(BaseModel):
    """Immutable compliance event for audit logging"""
    event_id: Optional[str] = None
    request_id: str
    agent_id: str
    event_type: EventType
    severity: Optional[SeverityLevel] = None
    data: Dict[str, Any]
    data_hash: Optional[str] = None
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    created_by: str = "system"


class ComplianceCheckRequest(BaseModel):
    """Request for compliance check"""
    request_id: str
    policy_id: str
    institutional_data: Dict[str, Any]
    document_paths: Optional[List[str]] = None
    use_aikosh_models: bool = True


class ComplianceCheckResponse(BaseModel):
    """Response from compliance check"""
    request_id: str
    status: AgentStatus
    violations: List[ComplianceViolation]
    audit_log_id: Optional[str] = None
    escalation_id: Optional[str] = None
    risk_level: SeverityLevel
    timestamp: datetime = Field(default_factory=datetime.utcnow)


class RiskScore(BaseModel):
    """Risk assessment result"""
    overall_risk_level: SeverityLevel
    risk_score: float  # 0.0 to 1.0
    violations: List[ComplianceViolation]
    recommendations: List[str]


class DocumentExtractionResult(BaseModel):
    """Result from document analysis"""
    text: str
    entities: Dict[str, List[str]]
    tables: List[List[List[str]]]
    confidence: float  # 0.0 to 1.0
    document_type: str
    requires_review: bool


# LangGraph State Definition
class ComplianceCheckState(BaseModel):
    """State machine state for compliance check workflow"""
    request_id: str
    policy_id: str
    raw_data: Dict[str, Any]
    normalized_data: Optional[Dict[str, Any]] = None
    extracted_documents: Optional[List[DocumentExtractionResult]] = None
    applicable_regulations: List[str] = Field(default_factory=list)
    risk_findings: Optional[RiskScore] = None
    audit_log_id: Optional[str] = None
    escalation_id: Optional[str] = None
    status: AgentStatus = AgentStatus.INTAKE
    error: Optional[str] = None
    events: List[ComplianceEvent] = Field(default_factory=list)
