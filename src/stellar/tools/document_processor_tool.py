"""Document Processor Tool

Processes scanned medical documents using Gemini Vision or Chitrarth VLM.
"""

from typing import Dict, Any, Optional
import logging

logger = logging.getLogger(__name__)


class DocumentProcessorTool:
    """
    Document processing tool using vision models.
    
    Primary: Gemini 1.5 Flash Vision
    Specialized: Chitrarth VLM (medical documents)
    """
    
    def __init__(self, gemini_client=None, chitrarth_endpoint: str = None):
        """
        Initialize document processor.
        
        Args:
            gemini_client: Initialized Gemini API client
            chitrarth_endpoint: Chitrarth VLM API endpoint
        """
        self.gemini_client = gemini_client
        self.chitrarth_endpoint = chitrarth_endpoint
        
        logger.info("Document Processor tool initialized")
    
    async def process(
        self,
        document_path: str,
        use_specialized_model: bool = False
    ) -> Dict[str, Any]:
        """
        Process document using vision model.
        
        Args:
            document_path: Path to document file
            use_specialized_model: Use Chitrarth for specialized medical documents
        
        Returns:
            Extracted text, entities, tables, and metadata
        """
        
        try:
            # Try specialized model if requested
            if use_specialized_model and self.chitrarth_endpoint:
                try:
                    result = await self._process_with_chitrarth(document_path)
                    logger.debug(f"Document processed with Chitrarth: {document_path}")
                    return result
                except Exception as e:
                    logger.warning(f"Chitrarth processing failed, using Gemini fallback: {str(e)}")
            
            # Use Gemini Vision
            result = await self._process_with_gemini_vision(document_path)
            logger.debug(f"Document processed with Gemini Vision: {document_path}")
            return result
            
        except Exception as e:
            logger.error(f"Document processing failed: {str(e)}")
            return {
                "text": "",
                "entities": {},
                "tables": [],
                "confidence": 0.0,
                "error": str(e)
            }
    
    async def _process_with_gemini_vision(self, document_path: str) -> Dict[str, Any]:
        """Process document with Gemini 1.5 Flash Vision"""
        
        try:
            import base64
            
            # Read document
            with open(document_path, 'rb') as f:
                document_data = base64.standard_b64encode(f.read()).decode('utf-8')
            
            # Determine mime type
            mime_type = self._get_mime_type(document_path)
            
            # Create message with vision content
            message = self.gemini_client.generate_content([
                {
                    "type": "image",
                    "mime_type": mime_type,
                    "data": document_data,
                },
                {
                    "type": "text",
                    "text": """Extract all text, entities, and tables from this medical document.
Return structured JSON with:
- text: full extracted text
- entities: named entities (patient_id, medication, diagnosis, etc.)
- tables: table data if present
- document_type: type of medical document
- confidence: extraction confidence (0-1)"""
                }
            ])
            
            # Parse response
            result = self._parse_vision_response(message.text)
            
            return result
            
        except Exception as e:
            logger.error(f"Gemini Vision error: {str(e)}")
            raise
    
    async def _process_with_chitrarth(self, document_path: str) -> Dict[str, Any]:
        """Process with Chitrarth specialized medical VLM"""
        
        # TODO: Implement Chitrarth API call
        logger.debug("Calling Chitrarth VLM")
        
        # This would call: requests.post(self.chitrarth_endpoint, files={...})
        # For now, return placeholder
        return {
            "text": "Document text extraction",
            "entities": {},
            "tables": [],
            "confidence": 0.85,
            "document_type": "medical_report"
        }
    
    def _get_mime_type(self, file_path: str) -> str:
        """Get MIME type for file"""
        
        mime_types = {
            '.pdf': 'application/pdf',
            '.jpg': 'image/jpeg',
            '.jpeg': 'image/jpeg',
            '.png': 'image/png',
            '.tiff': 'image/tiff',
            '.gif': 'image/gif'
        }
        
        ext = file_path.lower().split('.')[-1]
        ext = f".{ext}"
        
        return mime_types.get(ext, 'application/octet-stream')
    
    def _parse_vision_response(self, response_text: str) -> Dict[str, Any]:
        """Parse vision model response"""
        
        import json
        import re
        
        try:
            # Extract JSON from response
            json_match = re.search(r'\{.*\}', response_text, re.DOTALL)
            if json_match:
                result = json.loads(json_match.group())
                
                # Ensure all required fields
                result.setdefault('text', '')
                result.setdefault('entities', {})
                result.setdefault('tables', [])
                result.setdefault('confidence', 0.5)
                result.setdefault('document_type', 'unknown')
                
                return result
        except Exception as e:
            logger.warning(f"Failed to parse vision response: {str(e)}")
        
        # Return default
        return {
            "text": response_text,
            "entities": {},
            "tables": [],
            "confidence": 0.3,
            "document_type": "unknown"
        }
