"""Audit Trail Agent

Generates structured, audit-ready compliance reports.
Maintains immutable logs for traceability.
"""

from typing import Dict, Any
from stellar.types import (
    ComplianceCheckState,
    EventType,
    SeverityLevel,
    ComplianceEvent,
    AgentStatus
)
from stellar.logging_config import AuditLogger
from datetime import datetime
import json
import uuid

logger = __import__('logging').getLogger(__name__)
audit_logger = AuditLogger()


class AuditTrailAgent:
    """
    Audit trail generation and logging agent.
    
    Role: Generate immutable, tamper-evident compliance logs
    Goal: Create audit-ready compliance documentation for regulators
    """
    
    def __init__(self, audit_logger_tool):
        self.audit_logger_tool = audit_logger_tool
        self.agent_id = "audit_trail_agent"
    
    async def execute(self, state: ComplianceCheckState) -> ComplianceCheckState:
        """
        Execute audit trail generation and logging.
        
        Workflow:
        1. Compile all compliance findings
        2. Generate immutable audit log entry
        3. Create compliance summary
        4. Store audit_log_id in state
        5. Mark as completed
        """
        
        logger.info(f"Starting audit trail generation for request {state.request_id}")
        
        try:
            # Step 1: Compile compliance report
            audit_report = self._compile_audit_report(state)
            
            # Step 2: Generate immutable log entry
            audit_log_id = await self._create_immutable_log(state, audit_report)
            state.audit_log_id = audit_log_id
            
            # Step 3: Log successful audit generation
            await self._log_event(
                state,
                EventType.AUDIT_LOGGED,
                SeverityLevel.LOW,
                {
                    "audit_log_id": audit_log_id,
                    "total_violations": len(state.risk_findings.violations) if state.risk_findings else 0,
                    "overall_risk_level": state.risk_findings.overall_risk_level.value if state.risk_findings else "NONE"
                }
            )
            
            # Step 4: Mark request as completed
            state.status = AgentStatus.COMPLETED
            
            logger.info(f"Audit trail created: {audit_log_id} for request {state.request_id}")
            
        except Exception as e:
            logger.error(f"Audit trail generation failed: {str(e)}")
            state.error = f"Audit logging error: {str(e)}"
            state.status = AgentStatus.FAILED
            return state
        
        return state
    
    def _compile_audit_report(self, state: ComplianceCheckState) -> Dict[str, Any]:
        """Compile comprehensive audit report from compliance check"""
        
        report = {
            "report_id": str(uuid.uuid4()),
            "request_id": state.request_id,
            "policy_id": state.policy_id,
            "report_timestamp": datetime.utcnow().isoformat(),
            "applicable_regulations": state.applicable_regulations,
            "compliance_findings": {
                "total_violations": len(state.risk_findings.violations) if state.risk_findings else 0,
                "violations": [
                    {
                        "violation_id": v.violation_id,
                        "rule_id": v.rule_id,
                        "description": v.description,
                        "severity": v.severity.value,
                        "regulation_reference": v.regulation_reference,
                        "detected_at": v.timestamp.isoformat()
                    }
                    for v in (state.risk_findings.violations if state.risk_findings else [])
                ]
            },
            "risk_assessment": {
                "overall_risk_level": state.risk_findings.overall_risk_level.value if state.risk_findings else "NONE",
                "risk_score": state.risk_findings.risk_score if state.risk_findings else 0.0,
                "recommendations": state.risk_findings.recommendations if state.risk_findings else []
            },
            "audit_trail": [
                {
                    "event_id": e.event_id,
                    "agent_id": e.agent_id,
                    "event_type": e.event_type.value,
                    "severity": e.severity.value if e.severity else None,
                    "timestamp": e.timestamp.isoformat(),
                    "data": e.data
                }
                for e in state.events
            ],
            "report_status": "COMPLETED"
        }
        
        return report
    
    async def _create_immutable_log(
        self,
        state: ComplianceCheckState,
        audit_report: Dict[str, Any]
    ) -> str:
        """
        Create immutable compliance log entry in database.
        
        This is the critical compliance log that must be immutable and
        retained for 7 years per HIPAA requirements.
        """
        
        # Call audit logger tool to persist immutable log
        audit_log_id = await self.audit_logger_tool.create(
            request_id=state.request_id,
            policy_id=state.policy_id,
            report=audit_report,
            created_by=self.agent_id
        )
        
        logger.debug(f"Immutable audit log created with ID: {audit_log_id}")
        
        return audit_log_id
    
    async def _log_event(
        self,
        state: ComplianceCheckState,
        event_type: EventType,
        severity: SeverityLevel,
        details: Dict[str, Any]
    ):
        """Log audit trail generation event"""
        
        event = ComplianceEvent(
            request_id=state.request_id,
            agent_id=self.agent_id,
            event_type=event_type,
            severity=severity,
            data=details,
            created_by=self.agent_id
        )
        
        state.events.append(event)
        audit_logger.log_event(event.dict())
