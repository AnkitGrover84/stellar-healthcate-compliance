"""Agent module for STELLAR compliance system"""

from stellar.agents.regulatory_agent import RegulatoryAgent
from stellar.agents.data_ingestion_agent import DataIngestionAgent
from stellar.agents.document_analysis_agent import DocumentAnalysisAgent
from stellar.agents.risk_identification_agent import RiskIdentificationAgent
from stellar.agents.audit_trail_agent import AuditTrailAgent
from stellar.agents.human_in_loop_agent import HumanInLoopAgent

__all__ = [
    "RegulatoryAgent",
    "DataIngestionAgent",
    "DocumentAnalysisAgent",
    "RiskIdentificationAgent",
    "AuditTrailAgent",
    "HumanInLoopAgent",
]
