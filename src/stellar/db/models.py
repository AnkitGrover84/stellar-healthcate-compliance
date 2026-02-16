"""Database models for STELLAR compliance system"""

from datetime import datetime
from typing import Optional, Dict, Any


class ComplianceEventModel:
    """Model for immutable compliance events"""
    
    def __init__(
        self,
        audit_id: str,
        request_id: str,
        agent_id: str,
        event_type: str,
        severity: Optional[str],
        data: Dict[str, Any],
        data_hash: str,
        timestamp: datetime,
        created_by: str = "system"
    ):
        self.audit_id = audit_id
        self.request_id = request_id
        self.agent_id = agent_id
        self.event_type = event_type
        self.severity = severity
        self.data = data
        self.data_hash = data_hash
        self.timestamp = timestamp
        self.created_at = datetime.utcnow()
        self.created_by = created_by
    
    def dict(self):
        """Convert to dictionary"""
        return {
            "audit_id": self.audit_id,
            "request_id": self.request_id,
            "agent_id": self.agent_id,
            "event_type": self.event_type,
            "severity": self.severity,
            "data": self.data,
            "data_hash": self.data_hash,
            "timestamp": self.timestamp.isoformat(),
            "created_at": self.created_at.isoformat(),
            "created_by": self.created_by
        }


class AuditLogModel:
    """Model for comprehensive audit logs"""
    
    def __init__(
        self,
        audit_log_id: str,
        request_id: str,
        policy_id: str,
        report: Dict[str, Any],
        created_by: str = "system"
    ):
        self.audit_log_id = audit_log_id
        self.request_id = request_id
        self.policy_id = policy_id
        self.report = report
        self.created_at = datetime.utcnow()
        self.created_by = created_by
    
    def dict(self):
        """Convert to dictionary"""
        return {
            "audit_log_id": self.audit_log_id,
            "request_id": self.request_id,
            "policy_id": self.policy_id,
            "report": self.report,
            "created_at": self.created_at.isoformat(),
            "created_by": self.created_by
        }
