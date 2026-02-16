"""
STELLAR Healthcare Compliance Tracker

Multi-agent system for compliance monitoring powered by LangGraph,
Gemini 1.5 Flash, and AIKosh models on the IndiaAI Mission platform.
"""

__version__ = "0.1.0"
__author__ = "STELLAR Team"
__license__ = "MIT"

from stellar.agents import (
    RegulatoryAgent,
    DataIngestionAgent,
    DocumentAnalysisAgent,
    RiskIdentificationAgent,
    AuditTrailAgent,
    HumanInLoopAgent,
)

__all__ = [
    "RegulatoryAgent",
    "DataIngestionAgent",
    "DocumentAnalysisAgent",
    "RiskIdentificationAgent",
    "AuditTrailAgent",
    "HumanInLoopAgent",
]
