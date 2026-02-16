"""LangGraph orchestrator for STELLAR multi-agent system"""

from typing import Dict, Any
from langgraph.graph import StateGraph, END, START
from stellar.types import ComplianceCheckState, AgentStatus
import logging

logger = logging.getLogger(__name__)


class ComplianceOrchestrator:
    """
    LangGraph-based orchestrator for STELLAR agents.
    
    Orchestrates multi-agent compliance check workflow with state management.
    """
    
    def __init__(self, agents_dict: Dict[str, Any]):
        """
        Initialize orchestrator with agents.
        
        Args:
            agents_dict: Dictionary of initialized agents {name: agent_instance}
        """
        self.agents = agents_dict
        self.graph = None
        self.compiled_graph = None
        
        logger.info("ComplianceOrchestrator initialized")
    
    async def build_workflow(self) -> None:
        """
        Build LangGraph state machine workflow.
        
        Workflow:
        START
          ├─> data_ingestion_node
          ├─> document_analysis_node
          ├─> regulatory_lookup_node (parallel)
          ├─> risk_identification_node
          ├─> ROUTER [decision: risk_level]
          │   ├─ HIGH/CRITICAL -> human_in_loop_node
          │   └─ MEDIUM/LOW -> audit_trail_node
          └─> END
        """
        
        self.graph = StateGraph(ComplianceCheckState)
        
        # Add nodes
        self.graph.add_node("data_ingestion", self._data_ingestion_node)
        self.graph.add_node("document_analysis", self._document_analysis_node)
        self.graph.add_node("regulatory_lookup", self._regulatory_lookup_node)
        self.graph.add_node("risk_identification", self._risk_identification_node)
        self.graph.add_node("audit_trail", self._audit_trail_node)
        self.graph.add_node("human_in_loop", self._human_in_loop_node)
        
        # Set entry point
        self.graph.set_entry_point("data_ingestion")
        
        # Add edges
        self.graph.add_edge("data_ingestion", "document_analysis")
        self.graph.add_edge("data_ingestion", "regulatory_lookup")
        self.graph.add_edge("document_analysis", "risk_identification")
        self.graph.add_edge("regulatory_lookup", "risk_identification")
        
        # Conditional routing after risk identification
        self.graph.add_conditional_edges(
            "risk_identification",
            self._route_by_risk_level,
            {
                "escalate": "human_in_loop",
                "audit": "audit_trail",
                "end": END
            }
        )
        
        # End edges
        self.graph.add_edge("audit_trail", END)
        self.graph.add_edge("human_in_loop", "audit_trail")
        
        # Compile graph
        self.compiled_graph = self.graph.compile()
        
        logger.info("Compliance workflow graph built successfully")
    
    async def execute(self, state: ComplianceCheckState) -> ComplianceCheckState:
        """
        Execute compliance check workflow.
        
        Args:
            state: Initial compliance check state
        
        Returns:
            Final state after workflow execution
        """
        
        if not self.compiled_graph:
            await self.build_workflow()
        
        logger.info(f"Starting compliance check workflow: {state.request_id}")
        
        try:
            # Execute graph
            final_state = await self.compiled_graph.ainvoke(
                input=state.dict(),
                config={"recursion_limit": 100}
            )
            
            # Convert back to state object
            return ComplianceCheckState(**final_state)
            
        except Exception as e:
            logger.error(f"Workflow execution failed: {str(e)}")
            state.error = str(e)
            state.status = AgentStatus.FAILED
            return state
    
    async def _data_ingestion_node(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """Data ingestion node"""
        state_obj = ComplianceCheckState(**state)
        result = await self.agents["data_ingestion"].execute(state_obj)
        return result.dict()
    
    async def _document_analysis_node(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """Document analysis node"""
        state_obj = ComplianceCheckState(**state)
        result = await self.agents["document_analysis"].execute(state_obj)
        return result.dict()
    
    async def _regulatory_lookup_node(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """Regulatory lookup node"""
        state_obj = ComplianceCheckState(**state)
        result = await self.agents["regulatory"].execute(state_obj)
        return result.dict()
    
    async def _risk_identification_node(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """Risk identification node"""
        state_obj = ComplianceCheckState(**state)
        result = await self.agents["risk"].execute(state_obj)
        return result.dict()
    
    async def _audit_trail_node(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """Audit trail node"""
        state_obj = ComplianceCheckState(**state)
        result = await self.agents["audit_trail"].execute(state_obj)
        return result.dict()
    
    async def _human_in_loop_node(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """Human in loop node"""
        state_obj = ComplianceCheckState(**state)
        result = await self.agents["human_in_loop"].execute(state_obj)
        return result.dict()
    
    def _route_by_risk_level(self, state: Dict[str, Any]) -> str:
        """
        Route workflow based on identified risk level.
        
        HIGH/CRITICAL -> escalate to human review
        MEDIUM/LOW -> proceed to audit logging
        """
        
        state_obj = ComplianceCheckState(**state)
        
        if not state_obj.risk_findings:
            return "audit"
        
        if state_obj.risk_findings.overall_risk_level.value in ["HIGH", "CRITICAL"]:
            return "escalate"
        
        return "audit"
