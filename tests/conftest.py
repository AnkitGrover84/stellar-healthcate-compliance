"""Tests for STELLAR agents"""

import pytest
import uuid
from datetime import datetime
from stellar.types import (
    ComplianceCheckState,
    ComplianceViolation,
    SeverityLevel,
    EventType,
    AgentStatus,
    ComplianceEvent,
)


@pytest.fixture
def sample_state():
    """Create sample compliance check state"""
    return ComplianceCheckState(
        request_id=str(uuid.uuid4()),
        policy_id="HIPAA_001",
        raw_data={
            "institution_id": "hosp-001",
            "institution_type": "general_hospital",
            "data_type": "access_log",
            "records": [
                {
                    "id": "log-001",
                    "user_id": "user-123",
                    "patient_id": "patient-456",
                    "action": "read",
                    "timestamp": datetime.utcnow().isoformat()
                }
            ]
        }
    )


class TestAgentInitialization:
    """Test agent initialization"""
    
    def test_regulatory_agent_init(self):
        """Test regulatory agent initialization"""
        from stellar.agents import RegulatoryAgent
        
        # Mock tools
        mock_rag_tool = None
        mock_risk_scorer_tool = None
        
        agent = RegulatoryAgent(
            rag_tool=mock_rag_tool,
            risk_scorer_tool=mock_risk_scorer_tool
        )
        
        assert agent.agent_id == "regulatory_agent"


class TestCompliance EventCreation:
    """Test compliance event creation"""
    
    def test_event_creation(self):
        """Test creating compliance events"""
        
        event = ComplianceEvent(
            request_id="req-001",
            agent_id="risk_agent",
            event_type=EventType.VIOLATION_DETECTED,
            severity=SeverityLevel.HIGH,
            data={"violation": "unauthorized_access"},
            created_by="system"
        )
        
        assert event.request_id == "req-001"
        assert event.agent_id == "risk_agent"
        assert event.severity == SeverityLevel.HIGH


class TestComplianceViolation:
    """Test compliance violation models"""
    
    def test_violation_creation(self):
        """Test creating violations"""
        
        violation = ComplianceViolation(
            violation_id="v-001",
            rule_id="HIPAA_001",
            description="Unauthorized EHR access",
            severity=SeverityLevel.CRITICAL,
            regulation_reference="45 CFR § 164.308(a)(4)"
        )
        
        assert violation.rule_id == "HIPAA_001"
        assert violation.severity == SeverityLevel.CRITICAL


@pytest.mark.asyncio
class TestAgentExecution:
    """Test agent execution"""
    
    async def test_data_ingestion_agent(self, sample_state):
        """Test data ingestion agent execution"""
        from stellar.agents import DataIngestionAgent
        
        agent = DataIngestionAgent(validator_tool=None)
        
        result = await agent.execute(sample_state)
        
        assert result.normalized_data is not None
        assert result.status != AgentStatus.FAILED
