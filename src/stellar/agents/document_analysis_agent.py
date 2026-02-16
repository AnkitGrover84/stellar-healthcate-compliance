"""Document Analysis Agent

Uses OCR + NLP (via Chitrarth and Gemini Vision) to interpret scanned medical
reports, PDFs, and audit logs.
"""

from typing import Dict, Any, List, Optional
from stellar.types import (
    ComplianceCheckState,
    EventType,
    SeverityLevel,
    ComplianceEvent,
    DocumentExtractionResult,
    AgentStatus
)
from stellar.logging_config import AuditLogger
import logging

logger = logging.getLogger(__name__)
audit_logger = AuditLogger()


class DocumentAnalysisAgent:
    """
    Document analysis and extraction agent using vision models.
    
    Role: Extract actionable insights from scanned medical reports and PDFs
    Goal: Provide structured data for compliance analysis
    Tools: Gemini 1.5 Flash Vision (primary), Chitrarth VLM (specialized)
    """
    
    def __init__(self, document_processor_tool):
        self.document_processor_tool = document_processor_tool
        self.agent_id = "document_analysis_agent"
    
    async def execute(self, state: ComplianceCheckState) -> ComplianceCheckState:
        """
        Execute document analysis workflow.
        
        Workflow:
        1. Check for documents in request
        2. Process each document with vision model
        3. Extract text, entities, tables
        4. Validate extraction quality
        5. Update state with extracted data
        """
        
        # Skip if no documents present
        if not hasattr(state, 'document_paths') or not state.raw_data.get('document_paths'):
            logger.debug(f"No documents to analyze for request {state.request_id}")
            return state
        
        logger.info(f"Starting document analysis for request {state.request_id}")
        
        document_paths = state.raw_data.get('document_paths', [])
        extracted_results = []
        
        for doc_path in document_paths:
            try:
                result = await self._process_document(doc_path, state)
                if result:
                    extracted_results.append(result)
                    
            except Exception as e:
                logger.error(f"Error processing document {doc_path}: {str(e)}")
                # Continue processing other documents
        
        if extracted_results:
            state.extracted_documents = extracted_results
            
            await self._log_event(
                state,
                EventType.DOCUMENT_ANALYZED,
                SeverityLevel.LOW,
                {"documents_processed": len(extracted_results)}
            )
        
        return state
    
    async def _process_document(
        self,
        document_path: str,
        state: ComplianceCheckState
    ) -> Optional[DocumentExtractionResult]:
        """Process single document with vision model"""
        
        # Determine if document requires Chitrarth (specialized medical) or Gemini Vision
        use_chitrarth = self._should_use_chitrarth(document_path)
        
        result = await self.document_processor_tool.process(
            document_path=document_path,
            use_specialized_model=use_chitrarth
        )
        
        # Validate extraction confidence
        if result.get('confidence', 0) < 0.6:
            logger.warning(f"Low confidence extraction for {document_path}: {result['confidence']}")
        
        # Convert to DocumentExtractionResult
        extraction_result = DocumentExtractionResult(
            text=result.get('text', ''),
            entities=result.get('entities', {}),
            tables=result.get('tables', []),
            confidence=result.get('confidence', 0.0),
            document_type=result.get('document_type', 'unknown'),
            requires_review=result.get('confidence', 0.0) < 0.7
        )
        
        return extraction_result
    
    def _should_use_chitrarth(self, document_path: str) -> bool:
        """
        Determine if document should use Chitrarth (specialized VLM)
        based on document type and complexity.
        
        Chitrarth is used for:
        - Complex medical imaging reports
        - Handwritten medical notes
        - Nested table structures
        - Specialized forms
        """
        
        # Document types requiring Chitrath
        specialized_types = [
            '.jpg', '.jpeg', '.png',  # Medical images
            '.tiff',  # X-rays, scans
        ]
        
        for ext in specialized_types:
            if document_path.lower().endswith(ext):
                return True
        
        return False
    
    async def _log_event(
        self,
        state: ComplianceCheckState,
        event_type: EventType,
        severity: SeverityLevel,
        details: Dict[str, Any]
    ):
        """Log document analysis event to audit trail"""
        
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
