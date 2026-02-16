"""MCP-compatible tools for STELLAR agents"""

from stellar.tools.rag_query_tool import RAGQueryTool
from stellar.tools.risk_scorer_tool import RiskScorerTool
from stellar.tools.document_processor_tool import DocumentProcessorTool
from stellar.tools.audit_logger_tool import AuditLoggerTool
from stellar.tools.escalation_notifier_tool import EscalationNotifierTool

__all__ = [
    "RAGQueryTool",
    "RiskScorerTool",
    "DocumentProcessorTool",
    "AuditLoggerTool",
    "EscalationNotifierTool",
]
