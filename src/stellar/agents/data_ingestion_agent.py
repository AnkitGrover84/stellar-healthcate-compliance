"""Data Ingestion Agent

Securely ingests institutional policies, EHR logs, and operational data.
Normalizes formats for downstream processing.
"""

from typing import Dict, Any, Optional
from stellar.types import ComplianceCheckState, EventType, SeverityLevel, ComplianceEvent, AgentStatus
from stellar.logging_config import AuditLogger
import logging

logger = logging.getLogger(__name__)
audit_logger = AuditLogger()


class DataIngestionAgent:
    """
    Data ingestion and normalization agent.
    
    Role: Normalize institutional data from multiple sources
    Goal: Safely ingest and prepare data for compliance analysis
    """
    
    def __init__(self, validator_tool):
        self.validator_tool = validator_tool
        self.agent_id = "data_ingestion_agent"
    
    async def execute(self, state: ComplianceCheckState) -> ComplianceCheckState:
        """
        Execute data normalization and validation.
        
        Workflow:
        1. Validate input schema
        2. Normalize data formats
        3. Apply data minimization
        4. Redact DPDP-sensitive fields
        """
        logger.info(f"Starting data ingestion for request {state.request_id}")
        
        try:
            # Step 1: Validate input data schema
            is_valid = await self._validate_input(state.raw_data)
            if not is_valid:
                raise ValueError("Input data failed schema validation")
            
            # Step 2: Normalize data formats
            normalized = await self._normalize_data(state.raw_data)
            state.normalized_data = normalized
            
            # Step 3: Apply data minimization (DPDP compliance)
            minimized = self._apply_data_minimization(normalized)
            state.normalized_data = minimized
            
            # Step 4: Log successful ingestion
            await self._log_event(
                state,
                EventType.COMPLIANCE_CHECK,
                SeverityLevel.LOW,
                {"data_records_ingested": len(minimized.get("records", []))}
            )
            
            logger.info(f"Successfully ingested and normalized data for {state.request_id}")
            
        except Exception as e:
            logger.error(f"Data ingestion failed: {str(e)}")
            state.error = f"Data ingestion error: {str(e)}"
            state.status = AgentStatus.FAILED
            return state
        
        return state
    
    async def _validate_input(self, data: Dict[str, Any]) -> bool:
        """Validate input data against schema"""
        
        required_fields = ["institution_id", "data_type", "records"]
        
        for field in required_fields:
            if field not in data:
                logger.warning(f"Missing required field: {field}")
                return False
        
        # Call validator tool
        result = await self.validator_tool.validate(data)
        return result.get("is_valid", False)
    
    async def _normalize_data(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Normalize data formats to standard schema"""
        
        normalized = {
            "institution_id": data.get("institution_id"),
            "data_type": data.get("data_type"),
            "records": self._normalize_records(data.get("records", [])),
            "collection_timestamp": data.get("collection_timestamp"),
            "source_system": data.get("source_system", "unknown")
        }
        
        return normalized
    
    def _normalize_records(self, records: list) -> list:
        """Normalize individual data records"""
        
        normalized_records = []
        
        for record in records:
            normalized_record = {
                "record_id": record.get("id") or record.get("record_id"),
                "entity_type": record.get("type") or record.get("entity_type"),
                "timestamp": record.get("timestamp") or record.get("created_at"),
                "data": record.get("data") or record
            }
            normalized_records.append(normalized_record)
        
        return normalized_records
    
    def _apply_data_minimization(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Apply data minimization principle (DPDP Act compliance).
        Keep only necessary fields for compliance analysis.
        """
        
        # Unnecessary fields to remove
        unnecessary_fields = [
            "employee_ssn",
            "patient_home_address",
            "payment_card_info",
            "biometric_data"
        ]
        
        minimized_records = []
        
        for record in data.get("records", []):
            minimized_record = record.copy()
            
            # Remove unnecessary fields
            for field in unnecessary_fields:
                minimized_record.pop(field, None)
            
            minimized_records.append(minimized_record)
        
        data["records"] = minimized_records
        
        return data
    
    async def _log_event(
        self,
        state: ComplianceCheckState,
        event_type: EventType,
        severity: SeverityLevel,
        details: Dict[str, Any]
    ):
        """Log ingestion event to audit trail"""
        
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
