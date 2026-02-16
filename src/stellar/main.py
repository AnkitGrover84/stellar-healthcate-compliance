"""Main entry point for STELLAR compliance system"""

import asyncio
import logging
from typing import Dict, Any
from stellar.config import settings
from stellar.logging_config import configure_logging
from stellar.orchestrator import ComplianceOrchestrator
from stellar.agents import (
    RegulatoryAgent,
    DataIngestionAgent,
    DocumentAnalysisAgent,
    RiskIdentificationAgent,
    AuditTrailAgent,
    HumanInLoopAgent,
)
from stellar.tools import (
    RAGQueryTool,
    RiskScorerTool,
    DocumentProcessorTool,
    AuditLoggerTool,
    EscalationNotifierTool,
)
from stellar.integrations import GeminiIntegration, AIKoshIntegration, PostgreSQLAdapter
from stellar.types import ComplianceCheckState, ComplianceCheckRequest

# Configure logging
logger = configure_logging()


class STELLARSystem:
    """Main STELLAR compliance system"""
    
    def __init__(self):
        self.gemini = None
        self.aikosh = None
        self.db = None
        self.orchestrator = None
        self.initialized = False
    
    async def initialize(self):
        """Initialize STELLAR system"""
        
        logger.info("Initializing STELLAR Healthcare Compliance System v0.1.0")
        
        # Initialize integrations
        self.gemini = GeminiIntegration(
            api_key=settings.google_api_key,
            project_id=settings.gcp_project_id
        )
        await self.gemini.initialize()
        
        self.aikosh = AIKoshIntegration(
            param_endpoint=settings.aikosh_param_endpoint,
            chitrarth_endpoint=settings.aikosh_chitrarth_endpoint,
            api_key=settings.aikosh_api_key
        )
        
        self.db = PostgreSQLAdapter(settings.database_url)
        # Uncomment when DB is ready: await self.db.connect()
        
        # Initialize tools
        rag_tool = RAGQueryTool(
            faiss_index_path=settings.faiss_index_path,
            embedding_model=settings.policy_embed_model
        )
        
        risk_scorer_tool = RiskScorerTool(
            gemini_client=self.gemini.client,
            aikosh_endpoint=settings.aikosh_param_endpoint
        )
        
        document_processor_tool = DocumentProcessorTool(
            gemini_client=self.gemini.client,
            chitrarth_endpoint=settings.aikosh_chitrarth_endpoint
        )
        
        audit_logger_tool = AuditLoggerTool(db_adapter=self.db)
        
        escalation_notifier_tool = EscalationNotifierTool()
        
        # Initialize agents
        agents = {
            "regulatory": RegulatoryAgent(
                rag_tool=rag_tool,
                risk_scorer_tool=risk_scorer_tool
            ),
            "data_ingestion": DataIngestionAgent(
                validator_tool=None  # Placeholder
            ),
            "document_analysis": DocumentAnalysisAgent(
                document_processor_tool=document_processor_tool
            ),
            "risk": RiskIdentificationAgent(
                risk_scorer_tool=risk_scorer_tool,
                use_aikosh=self.aikosh.is_available()
            ),
            "audit_trail": AuditTrailAgent(
                audit_logger_tool=audit_logger_tool
            ),
            "human_in_loop": HumanInLoopAgent(
                escalation_notifier_tool=escalation_notifier_tool
            ),
        }
        
        # Initialize orchestrator
        self.orchestrator = ComplianceOrchestrator(agents)
        await self.orchestrator.build_workflow()
        
        self.initialized = True
        logger.info("STELLAR system initialized successfully")
    
    async def check_compliance(self, request: ComplianceCheckRequest) -> Dict:
        """
        Execute compliance check.
        
        Args:
            request: Compliance check request
        
        Returns:
            Compliance check response
        """
        
        if not self.initialized:
            raise RuntimeError("STELLAR system not initialized")
        
        # Create initial state
        state = ComplianceCheckState(
            request_id=request.request_id,
            policy_id=request.policy_id,
            raw_data=request.institutional_data
        )
        
        # Execute workflow
        final_state = await self.orchestrator.execute(state)
        
        return {
            "request_id": final_state.request_id,
            "status": final_state.status.value,
            "violations": [v.dict() for v in (final_state.risk_findings.violations if final_state.risk_findings else [])],
            "risk_level": final_state.risk_findings.overall_risk_level.value if final_state.risk_findings else "UNKNOWN",
            "audit_log_id": final_state.audit_log_id,
            "escalation_id": final_state.escalation_id,
            "error": final_state.error
        }
    
    async def shutdown(self):
        """Shutdown STELLAR system"""
        
        if self.db:
            await self.db.disconnect()
        
        logger.info("STELLAR system shutdown complete")


# Global instance
stellar_system = None


async def initialize_stellar():
    """Initialize global STELLAR instance"""
    
    global stellar_system
    stellar_system = STELLARSystem()
    await stellar_system.initialize()


async def get_stellar() -> STELLARSystem:
    """Get global STELLAR instance"""
    
    global stellar_system
    if stellar_system is None:
        await initialize_stellar()
    
    return stellar_system


if __name__ == "__main__":
    # Example usage
    async def main():
        stellar = await get_stellar()
        
        # Example compliance check request
        request = ComplianceCheckRequest(
            request_id="req-001",
            policy_id="HIPAA_001",
            institutional_data={
                "institution_id": "hosp-123",
                "institution_type": "general_hospital",
                "data_type": "ehr_logs",
                "records": [
                    {
                        "id": "log-001",
                        "type": "access_log",
                        "timestamp": "2026-02-12T10:00:00Z",
                        "user_id": "user-123",
                        "patient_id": "patient-456",
                        "action": "read"
                    }
                ]
            }
        )
        
        result = await stellar.check_compliance(request)
        print(result)
        
        await stellar.shutdown()
    
    asyncio.run(main())
