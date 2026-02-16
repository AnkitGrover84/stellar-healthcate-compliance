"""Regulatory & Compliance Agent (STELLAR)

Central orchestrator for compliance monitoring and reporting.
Interfaces with institutional data, RAG policies, and regulatory updates.
"""

from typing import Dict, Any, List
from stellar.types import ComplianceCheckState, EventType, SeverityLevel, ComplianceEvent
from stellar.logging_config import AuditLogger
import logging

logger = logging.getLogger(__name__)
audit_logger = AuditLogger()


class RegulatoryAgent:
    """
    Central compliance orchestrator agent.
    
    Role: Monitor institutional operations against regulatory requirements
    Goal: Ensure compliance with HIPAA, DPDP Act, DISHA, NABH standards
    """
    
    def __init__(self, rag_tool, risk_scorer_tool):
        self.rag_tool = rag_tool
        self.risk_scorer_tool = risk_scorer_tool
        self.agent_id = "regulatory_agent"
    
    async def execute(self, state: ComplianceCheckState) -> ComplianceCheckState:
        """
        Execute regulatory compliance check.
        
        Workflow:
        1. Query RAG for applicable policies
        2. Pass to risk scorer
        3. Update state with findings
        """
        logger.info(f"Starting regulatory compliance check for request {state.request_id}")
        
        # Step 1: Query applicable policies from RAG
        try:
            regulations = await self.query_applicable_policies(
                policy_id=state.policy_id,
                institutional_context=state.normalized_data or state.raw_data
            )
            state.applicable_regulations = regulations
            
            # Log event
            await self._log_event(
                state,
                EventType.COMPLIANCE_CHECK,
                SeverityLevel.LOW,
                {"regulations_found": len(regulations)}
            )
            
            logger.info(f"Found {len(regulations)} applicable regulations for {state.policy_id}")
            
        except Exception as e:
            logger.error(f"Error querying policies: {str(e)}")
            state.error = f"Policy query failed: {str(e)}"
            state.status = "failed"
            return state
        
        return state
    
    async def query_applicable_policies(
        self,
        policy_id: str,
        institutional_context: Dict[str, Any]
    ) -> List[str]:
        """Query RAG index for applicable compliance policies"""
        
        # Build query from institutional context
        context_summary = self._build_context_summary(institutional_context)
        query = f"Applicable compliance rules for {policy_id}: {context_summary}"
        
        # Call RAG tool
        results = await self.rag_tool.query(query, top_k=5)
        
        # Extract policy IDs
        regulation_ids = [r.get("id") for r in results if "id" in r]
        
        return regulation_ids
    
    def _build_context_summary(self, context: Dict[str, Any]) -> str:
        """Build summary of institutional context for policy queries"""
        
        summary_parts = []
        
        if "institution_type" in context:
            summary_parts.append(f"Institution: {context['institution_type']}")
        
        if "data_types" in context:
            summary_parts.append(f"Data types: {', '.join(context['data_types'])}")
        
        if "jurisdiction" in context:
            summary_parts.append(f"Jurisdiction: {context['jurisdiction']}")
        
        return "; ".join(summary_parts) if summary_parts else "General healthcare"
    
    async def _log_event(
        self,
        state: ComplianceCheckState,
        event_type: EventType,
        severity: SeverityLevel,
        details: Dict[str, Any]
    ):
        """Log compliance event to immutable audit trail"""
        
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
