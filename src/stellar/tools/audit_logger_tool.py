"""Audit Logger Tool

Logs compliance events to immutable PostgreSQL audit trail.
"""

from typing import Dict, Any, Optional
import logging
import uuid
from datetime import datetime

logger = logging.getLogger(__name__)


class AuditLoggerTool:
    """
    Tool for creating immutable audit log entries.
    
    Ensures compliance event logs cannot be modified (HIPAA requirement).
    """
    
    def __init__(self, db_adapter):
        """
        Initialize audit logger.
        
        Args:
            db_adapter: PostgreSQL database adapter
        """
        self.db_adapter = db_adapter
        
        logger.info("Audit Logger tool initialized")
    
    async def create(
        self,
        request_id: str,
        policy_id: str,
        report: Dict[str, Any],
        created_by: str = "system"
    ) -> str:
        """
        Create immutable audit log entry.
        
        Args:
            request_id: Original compliance check request ID
            policy_id: Policy being checked
            report: Compliance report findings
            created_by: User/agent creating the log
        
        Returns:
            Audit log ID
        """
        
        try:
            # Generate audit log ID
            audit_log_id = str(uuid.uuid4())
            
            # Compute data hash for tamper detection
            import hashlib
            import json
            
            report_json = json.dumps(report, sort_keys=True)
            data_hash = hashlib.sha256(report_json.encode()).hexdigest()
            
            # Create audit log entry
            log_entry = {
                "audit_id": audit_log_id,
                "request_id": request_id,
                "policy_id": policy_id,
                "report": report,
                "data_hash": data_hash,
                "created_at": datetime.utcnow(),
                "created_by": created_by
            }
            
            # Store in database (immutable insert only)
            await self.db_adapter.insert_audit_log(log_entry)
            
            logger.info(f"Immutable audit log created: {audit_log_id}")
            
            return audit_log_id
            
        except Exception as e:
            logger.error(f"Failed to create audit log: {str(e)}")
            raise
    
    async def retrieve(self, request_id: str) -> list:
        """
        Retrieve audit logs for a request (READ ONLY).
        
        Args:
            request_id: Compliance check request ID
        
        Returns:
            List of audit log entries
        """
        
        try:
            logs = await self.db_adapter.query_audit_logs(request_id)
            logger.debug(f"Retrieved {len(logs)} audit logs for request {request_id}")
            return logs
            
        except Exception as e:
            logger.error(f"Failed to retrieve audit logs: {str(e)}")
            return []
    
    async def verify_immutability(self, audit_log_id: str) -> bool:
        """
        Verify audit log has not been tampered with.
        
        Args:
            audit_log_id: Audit log ID to verify
        
        Returns:
            True if log is intact, False if tamper detected
        """
        
        try:
            log_entry = await self.db_adapter.get_audit_log(audit_log_id)
            
            if not log_entry:
                logger.warning(f"Audit log not found: {audit_log_id}")
                return False
            
            # Recompute hash and compare
            import hashlib
            import json
            
            report_json = json.dumps(log_entry['report'], sort_keys=True)
            computed_hash = hashlib.sha256(report_json.encode()).hexdigest()
            stored_hash = log_entry['data_hash']
            
            if computed_hash != stored_hash:
                logger.error(f"TAMPER DETECTED in audit log: {audit_log_id}")
                return False
            
            logger.debug(f"Audit log integrity verified: {audit_log_id}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to verify audit log: {str(e)}")
            return False
