"""Unit tests for STELLAR agents"""

import pytest
from stellar.agents.data_ingestion_agent import DataIngestionAgent
from stellar.agents.regulatory_agent import RegulatoryAgent


class TestDataIngestionAgent:
    """Tests for Data Ingestion Agent"""
    
    @pytest.mark.asyncio
    async def test_data_minimization(self):
        """Test data minimization principle"""
        
        agent = DataIngestionAgent(validator_tool=None)
        
        # Sample data with unnecessary fields
        data = {
            "institution_id": "hosp-001",
            "records": [
                {
                    "patient_id": "p-123",
                    "employee_ssn": "123-45-6789",  # Should be removed
                    "diagnosis": "Hypertension"
                }
            ]
        }
        
        # Apply minimization
        minimized = agent._apply_data_minimization(data)
        
        # Verify unnecessary field was removed
        assert "employee_ssn" not in minimized["records"][0]
        assert "patient_id" in minimized["records"][0]
        assert "diagnosis" in minimized["records"][0]


class TestRegulatoryAgent:
    """Tests for Regulatory Agent"""
    
    def test_context_summary_building(self):
        """Test building context summary for RAG queries"""
        
        agent = RegulatoryAgent(rag_tool=None, risk_scorer_tool=None)
        
        context = {
            "institution_type": "teaching_hospital",
            "data_types": ["ehr", "lab_results"],
            "jurisdiction": "india"
        }
        
        summary = agent._build_context_summary(context)
        
        assert "teaching_hospital" in summary
        assert "india" in summary
