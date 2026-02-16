"""Risk Scorer Tool

Scores compliance violations using Gemini 1.5 Flash or Param-1-7B-MoE.
"""

from typing import Dict, Any, List
import logging

logger = logging.getLogger(__name__)


class RiskScorerTool:
    """
    Risk scoring tool for compliance violation detection.
    
    Primary: Param-1-7B-MoE (AIKosh specialized compliance model)
    Fallback: Gemini 1.5 Flash
    """
    
    def __init__(self, gemini_client=None, aikosh_endpoint: str = None):
        """
        Initialize risk scorer.
        
        Args:
            gemini_client: Initialized Gemini API client
            aikosh_endpoint: AIKosh API endpoint
        """
        self.gemini_client = gemini_client
        self.aikosh_endpoint = aikosh_endpoint
        
        logger.info("Risk Scorer tool initialized")
    
    async def score(
        self,
        data: Dict[str, Any],
        regulations: List[str],
        use_aikosh: bool = True
    ) -> Dict[str, Any]:
        """
        Score compliance risk for institutional data.
        
        Args:
            data: Institutional data for analysis
            regulations: List of applicable regulation IDs
            use_aikosh: Whether to try AIKosh model first
        
        Returns:
            Risk assessment result with violations and recommendations
        """
        
        try:
            # Try AIKosh if available and requested
            if use_aikosh and self.aikosh_endpoint:
                try:
                    result = await self._score_with_aikosh(data, regulations)
                    logger.debug("Risk scoring completed with AIKosh")
                    return result
                except Exception as e:
                    logger.warning(f"AIKosh scoring failed, falling back to Gemini: {str(e)}")
            
            # Fallback to Gemini
            result = await self._score_with_gemini(data, regulations)
            logger.debug("Risk scoring completed with Gemini")
            return result
            
        except Exception as e:
            logger.error(f"Risk scoring failed: {str(e)}")
            # Return safe default
            return {
                "risk_level": "HIGH",
                "risk_score": 0.5,
                "violations": [],
                "recommendations": ["Manual review recommended"]
            }
    
    async def _score_with_aikosh(
        self,
        data: Dict[str, Any],
        regulations: List[str]
    ) -> Dict[str, Any]:
        """Score with AIKosh Param-1-7B-MoE model"""
        
        # TODO: Implement AIKosh API call
        prompt = self._build_scoring_prompt(data, regulations)
        
        logger.debug("Calling AIKosh Param-1-7B-MoE")
        
        # This would call: requests.post(self.aikosh_endpoint, json={...})
        # For now, return placeholder
        return {
            "risk_level": "MEDIUM",
            "risk_score": 0.4,
            "violations": [],
            "recommendations": []
        }
    
    async def _score_with_gemini(
        self,
        data: Dict[str, Any],
        regulations: List[str]
    ) -> Dict[str, Any]:
        """Score with Gemini 1.5 Flash model"""
        
        prompt = self._build_scoring_prompt(data, regulations)
        
        try:
            response = self.gemini_client.generate_content(prompt)
            
            # Parse response
            result = self._parse_gemini_response(response.text)
            
            return result
            
        except Exception as e:
            logger.error(f"Gemini scoring error: {str(e)}")
            raise
    
    def _build_scoring_prompt(
        self,
        data: Dict[str, Any],
        regulations: List[str]
    ) -> str:
        """Build prompt for LLM risk scoring"""
        
        prompt = f"""You are a healthcare compliance expert. Analyze the following 
institutional data against the applicable regulations and identify compliance violations.

INSTITUTIONAL DATA:
{str(data)}

APPLICABLE REGULATIONS:
{', '.join(regulations)}

Please provide:
1. Overall risk level (LOW, MEDIUM, HIGH, CRITICAL)
2. Risk score (0.0 to 1.0)
3. List of violations with severity
4. Recommendations for remediation

Format your response as JSON."""
        
        return prompt
    
    def _parse_gemini_response(self, response_text: str) -> Dict[str, Any]:
        """Parse LLM response into structured format"""
        
        import json
        import re
        
        try:
            # Extract JSON from response
            json_match = re.search(r'\{.*\}', response_text, re.DOTALL)
            if json_match:
                result = json.loads(json_match.group())
                return result
        except Exception as e:
            logger.warning(f"Failed to parse Gemini response: {str(e)}")
        
        # Return safe default if parsing fails
        return {
            "risk_level": "MEDIUM",
            "risk_score": 0.5,
            "violations": [],
            "recommendations": ["Unable to parse response, manual review recommended"]
        }
