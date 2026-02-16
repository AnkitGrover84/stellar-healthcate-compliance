"""Risk Identification Agent

Applies fine-tuned Param-1-7B-MoE (or Gemini fallback) to detect anomalies,
unauthorized access, or non-compliant practices.
"""

from typing import Dict, Any, List
from stellar.types import (
    ComplianceCheckState,
    EventType,
    SeverityLevel,
    ComplianceEvent,
    ComplianceViolation,
    RiskScore,
    AgentStatus
)
from stellar.logging_config import AuditLogger
from datetime import datetime
import logging

logger = logging.getLogger(__name__)
audit_logger = AuditLogger()


class RiskIdentificationAgent:
    """
    Risk identification and scoring agent.
    
    Role: Identify anomalies and compliance violations
    Goal: Score compliance risk with high precision
    Primary Model: Param-1-7B-MoE (AIKosh specialized compliance model)
    Fallback Model: Gemini 1.5 Flash
    """
    
    def __init__(self, risk_scorer_tool, use_aikosh: bool = True):
        self.risk_scorer_tool = risk_scorer_tool
        self.use_aikosh = use_aikosh
        self.agent_id = "risk_identification_agent"
    
    async def execute(self, state: ComplianceCheckState) -> ComplianceCheckState:
        """
        Execute risk identification and scoring.
        
        Workflow:
        1. Prepare data for risk analysis
        2. Call risk scorer (Param-1-7B or Gemini)
        3. Extract violations and risk score
        4. Determine if escalation needed
        5. Update state with findings
        """
        
        logger.info(f"Starting risk identification for request {state.request_id}")
        
        # Prepare analysis data
        analysis_data = self._prepare_analysis_data(state)
        
        if not analysis_data:
            logger.warning(f"No data available for risk analysis in {state.request_id}")
            return state
        
        try:
            # Call risk scorer
            risk_result = await self.risk_scorer_tool.score(
                data=analysis_data,
                regulations=state.applicable_regulations,
                use_aikosh=self.use_aikosh
            )
            
            # Parse violations
            violations = self._parse_violations(risk_result.get('violations', []))
            
            # Create risk score
            risk_score = RiskScore(
                overall_risk_level=self._get_severity(risk_result.get('risk_level', 'LOW')),
                risk_score=risk_result.get('risk_score', 0.0),
                violations=violations,
                recommendations=risk_result.get('recommendations', [])
            )
            
            state.risk_findings = risk_score
            
            # Log event with violation details
            await self._log_event(
                state,
                EventType.RISK_SCORED,
                risk_score.overall_risk_level,
                {
                    "violations_count": len(violations),
                    "risk_score": risk_score.risk_score,
                    "risk_level": risk_score.overall_risk_level.value
                }
            )
            
            logger.info(f"Risk analysis complete: {risk_score.overall_risk_level} "
                       f"({risk_score.risk_score:.2f}), {len(violations)} violations found")
            
        except Exception as e:
            logger.error(f"Risk scoring failed: {str(e)}")
            state.error = f"Risk scoring error: {str(e)}"
            state.status = AgentStatus.FAILED
            return state
        
        return state
    
    def _prepare_analysis_data(self, state: ComplianceCheckState) -> Dict[str, Any]:
        """Prepare institutional data for risk analysis"""
        
        analysis_data = {
            "institutional_data": state.normalized_data or state.raw_data,
            "extracted_documents": [
                doc.dict() for doc in (state.extracted_documents or [])
            ],
            "context": {
                "policy_id": state.policy_id,
                "request_id": state.request_id,
                "timestamp": datetime.utcnow().isoformat()
            }
        }
        
        return analysis_data
    
    def _parse_violations(self, violation_list: list) -> List[ComplianceViolation]:
        """Parse and structure violation results"""
        
        violations = []
        
        for violation in violation_list:
            try:
                v = ComplianceViolation(
                    violation_id=violation.get('violation_id', f"v_{len(violations)}"),
                    rule_id=violation.get('rule_id', ''),
                    description=violation.get('description', ''),
                    severity=self._get_severity(violation.get('severity', 'LOW')),
                    regulation_reference=violation.get('regulation_reference', 'Unknown')
                )
                violations.append(v)
            except Exception as e:
                logger.warning(f"Error parsing violation: {str(e)}")
                continue
        
        return violations
    
    def _get_severity(self, severity_str: str) -> SeverityLevel:
        """Convert string to SeverityLevel enum"""
        
        severity_map = {
            'low': SeverityLevel.LOW,
            'medium': SeverityLevel.MEDIUM,
            'high': SeverityLevel.HIGH,
            'critical': SeverityLevel.CRITICAL
        }
        
        return severity_map.get(severity_str.lower(), SeverityLevel.LOW)
    
    async def _log_event(
        self,
        state: ComplianceCheckState,
        event_type: EventType,
        severity: SeverityLevel,
        details: Dict[str, Any]
    ):
        """Log risk identification event to audit trail"""
        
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
