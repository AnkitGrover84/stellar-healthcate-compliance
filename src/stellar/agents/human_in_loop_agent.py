"""Human-in-the-Loop Agent

Flags high-risk issues for manual review.
Provides explainability dashboards for compliance officers.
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
import uuid

logger = __import__('logging').getLogger(__name__)
audit_logger = AuditLogger()


class HumanInLoopAgent:
    """
    Human-in-the-loop escalation and review agent.
    
    Role: Flag high-risk issues and provide explainability to compliance officers
    Goal: Enable informed human decision-making on compliance violations
    """
    
    def __init__(self, escalation_notifier_tool):
        self.escalation_notifier_tool = escalation_notifier_tool
        self.agent_id = "human_in_loop_agent"
    
    async def execute(self, state: ComplianceCheckState) -> ComplianceCheckState:
        """
        Execute human-in-the-loop escalation workflow.
        
        Workflow:
        1. Check if escalation is required (HIGH/CRITICAL risk)
        2. Create escalation ticket
        3. Generate explainability summary
        4. Notify compliance officers
        5. Update state with escalation info
        """
        
        # Only escalate if there are HIGH or CRITICAL violations
        if not self._requires_escalation(state):
            logger.debug(f"No escalation required for request {state.request_id}")
            return state
        
        logger.info(f"Creating escalation for request {state.request_id}")
        
        try:
            # Step 1: Create escalation ticket
            escalation_id = await self._create_escalation_ticket(state)
            state.escalation_id = escalation_id
            
            # Step 2: Generate explainability summary for compliance officer
            explainability_report = self._generate_explainability_report(state)
            
            # Step 3: Notify compliance officers
            await self._notify_compliance_officer(
                request_id=state.request_id,
                escalation_id=escalation_id,
                severity=state.risk_findings.overall_risk_level,
                summary=explainability_report
            )
            
            # Step 4: Log escalation event
            await self._log_event(
                state,
                EventType.ESCALATION_CREATED,
                state.risk_findings.overall_risk_level,
                {
                    "escalation_id": escalation_id,
                    "violations_count": len(state.risk_findings.violations) if state.risk_findings else 0,
                    "risk_level": state.risk_findings.overall_risk_level.value if state.risk_findings else "NONE"
                }
            )
            
            # Mark as escalated
            state.status = AgentStatus.ESCALATED
            
            logger.info(f"Escalation created: {escalation_id} for request {state.request_id}")
            
        except Exception as e:
            logger.error(f"Escalation creation failed: {str(e)}")
            state.error = f"Escalation error: {str(e)}"
            # Don't fail the overall workflow, just log the error
        
        return state
    
    def _requires_escalation(self, state: ComplianceCheckState) -> bool:
        """Determine if escalation to human is required"""
        
        if not state.risk_findings:
            return False
        
        # Escalate if risk level is HIGH or CRITICAL
        escalation_levels = [SeverityLevel.HIGH, SeverityLevel.CRITICAL]
        
        return state.risk_findings.overall_risk_level in escalation_levels
    
    async def _create_escalation_ticket(self, state: ComplianceCheckState) -> str:
        """Create escalation ticket for compliance officer review"""
        
        escalation_ticket = {
            "escalation_id": str(uuid.uuid4()),
            "request_id": state.request_id,
            "created_at": datetime.utcnow().isoformat(),
            "severity": state.risk_findings.overall_risk_level.value if state.risk_findings else "UNKNOWN",
            "violations_count": len(state.risk_findings.violations) if state.risk_findings else 0,
            "status": "pending_review",
            "assigned_to": "compliance_officer",
            "policy_id": state.policy_id
        }
        
        # Store ticket somewhere (DB, external system, etc.)
        escalation_id = escalation_ticket["escalation_id"]
        
        logger.debug(f"Escalation ticket created: {escalation_id}")
        
        return escalation_id
    
    def _generate_explainability_report(self, state: ComplianceCheckState) -> Dict[str, Any]:
        """Generate explainability report for compliance officer"""
        
        violations_summary = []
        
        if state.risk_findings:
            for violation in state.risk_findings.violations:
                violations_summary.append({
                    "violation_id": violation.violation_id,
                    "rule_id": violation.rule_id,
                    "description": violation.description,
                    "severity": violation.severity.value,
                    "regulation": violation.regulation_reference,
                    "explanation": self._generate_violation_explanation(violation)
                })
        
        report = {
            "request_id": state.request_id,
            "escalation_reason": "High compliance risk requires manual review",
            "risk_level": state.risk_findings.overall_risk_level.value if state.risk_findings else "NONE",
            "risk_score": state.risk_findings.risk_score if state.risk_findings else 0.0,
            "violations": violations_summary,
            "recommendations": state.risk_findings.recommendations if state.risk_findings else [],
            "applicable_regulations": state.applicable_regulations,
            "generated_at": datetime.utcnow().isoformat()
        }
        
        return report
    
    def _generate_violation_explanation(self, violation) -> str:
        """Generate human-friendly explanation of violation"""
        
        explanations = {
            "HIPAA_001": "Unauthorized access to patient Electronic Health Record (EHR) detected. This violates 45 CFR § 164.308(a)(4) Access Accountability requirements.",
            "DPDP_001": "Patient data processed without valid consent. This violates DPDP Act Section 4 Purpose Limitation rules.",
            "DISHA_001": "Unauthorized modification to clinical record detected. This violates DISHA Guidelines Section 3 Data Integrity requirements.",
            "NABH_001": "Potential medication safety issue detected. This violates NABH patient safety standards."
        }
        
        return explanations.get(
            violation.rule_id,
            f"{violation.description}. Reference: {violation.regulation_reference}"
        )
    
    async def _notify_compliance_officer(
        self,
        request_id: str,
        escalation_id: str,
        severity: SeverityLevel,
        summary: Dict[str, Any]
    ):
        """Notify compliance officer of escalation"""
        
        notification = {
            "request_id": request_id,
            "escalation_id": escalation_id,
            "severity": severity.value,
            "message": f"Compliance escalation detected: {severity.value} risk requires review",
            "summary": summary,
            "action_required": "Review and approve/reject escalation"
        }
        
        # Call escalation notifier tool (email, SMS, dashboard notification, etc.)
        await self.escalation_notifier_tool.notify(notification)
        
        logger.info(f"Compliance officer notified of escalation: {escalation_id}")
    
    async def _log_event(
        self,
        state: ComplianceCheckState,
        event_type: EventType,
        severity: SeverityLevel,
        details: Dict[str, Any]
    ):
        """Log escalation event to audit trail"""
        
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
