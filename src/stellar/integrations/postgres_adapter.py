"""PostgreSQL Database Adapter

Manages connection to PostgreSQL database for immutable audit logging.
"""

from typing import Dict, Any, List, Optional
import logging

logger = logging.getLogger(__name__)


class PostgreSQLAdapter:
    """PostgreSQL database adapter for STELLAR compliance system"""
    
    def __init__(self, database_url: str):
        """
        Initialize PostgreSQL adapter.
        
        Args:
            database_url: PostgreSQL connection URL
        """
        self.database_url = database_url
        self.conn = None
        
        logger.info("PostgreSQL Adapter initialized")
    
    async def connect(self):
        """Establish database connection"""
        
        try:
            import asyncpg
            
            self.conn = await asyncpg.connect(self.database_url)
            logger.info("Connected to PostgreSQL database")
            
        except Exception as e:
            logger.error(f"Failed to connect to database: {str(e)}")
            raise
    
    async def disconnect(self):
        """Close database connection"""
        
        if self.conn:
            await self.conn.close()
            logger.info("Disconnected from PostgreSQL database")
    
    async def insert_audit_log(self, log_entry: Dict[str, Any]) -> str:
        """
        Insert immutable audit log entry.
        
        Args:
            log_entry: Audit log entry data
        
        Returns:
            Audit ID
        """
        
        if not self.conn:
            raise RuntimeError("Database connection not established")
        
        try:
            query = """
            INSERT INTO compliance_events 
            (audit_id, request_id, policy_id, report, data_hash, created_at, created_by)
            VALUES ($1, $2, $3, $4, $5, $6, $7)
            RETURNING audit_id
            """
            
            audit_id = await self.conn.fetchval(
                query,
                log_entry['audit_id'],
                log_entry['request_id'],
                log_entry['policy_id'],
                log_entry['report'],
                log_entry['data_hash'],
                log_entry['created_at'],
                log_entry['created_by']
            )
            
            logger.debug(f"Audit log inserted: {audit_id}")
            return audit_id
            
        except Exception as e:
            logger.error(f"Failed to insert audit log: {str(e)}")
            raise
    
    async def query_audit_logs(self, request_id: str) -> List[Dict[str, Any]]:
        """
        Query audit logs for a request.
        
        Args:
            request_id: Compliance check request ID
        
        Returns:
            List of audit log entries
        """
        
        if not self.conn:
            raise RuntimeError("Database connection not established")
        
        try:
            query = """
            SELECT * FROM compliance_events
            WHERE request_id = $1
            ORDER BY created_at ASC
            """
            
            rows = await self.conn.fetch(query, request_id)
            
            logs = [dict(row) for row in rows]
            
            logger.debug(f"Retrieved {len(logs)} audit logs for request {request_id}")
            return logs
            
        except Exception as e:
            logger.error(f"Failed to query audit logs: {str(e)}")
            return []
    
    async def get_audit_log(self, audit_id: str) -> Optional[Dict[str, Any]]:
        """
        Retrieve specific audit log entry.
        
        Args:
            audit_id: Audit log ID
        
        Returns:
            Audit log entry or None
        """
        
        if not self.conn:
            raise RuntimeError("Database connection not established")
        
        try:
            query = "SELECT * FROM compliance_events WHERE audit_id = $1"
            
            row = await self.conn.fetchrow(query, audit_id)
            
            if row:
                return dict(row)
            
            return None
            
        except Exception as e:
            logger.error(f"Failed to get audit log: {str(e)}")
            return None
