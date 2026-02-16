"""Google ADK & Gemini Integration

Provides integration with Google Cloud AI and Gemini 1.5 Flash model.
"""

from typing import Optional
import logging

logger = logging.getLogger(__name__)


class GeminiIntegration:
    """Integration with Google Gemini 1.5 Flash API"""
    
    def __init__(self, api_key: Optional[str] = None, project_id: Optional[str] = None):
        """
        Initialize Gemini integration.
        
        Args:
            api_key: Google API key for Gemini
            project_id: GCP project ID
        """
        self.api_key = api_key
        self.project_id = project_id
        self.client = None
        self.initialized = False
        
        logger.info("Gemini Integration initialized")
    
    async def initialize(self):
        """Initialize Gemini client"""
        
        try:
            import google.generativeai as genai
            
            if self.api_key:
                genai.configure(api_key=self.api_key)
            
            self.client = genai.GenerativeModel('gemini-1.5-flash')
            self.initialized = True
            
            logger.info("Gemini client initialized successfully")
            
        except Exception as e:
            logger.error(f"Failed to initialize Gemini: {str(e)}")
            raise
    
    async def generate_content(
        self,
        prompt: str,
        max_tokens: int = 4096,
        temperature: float = 0.3
    ) -> str:
        """
        Generate content using Gemini.
        
        Args:
            prompt: Input prompt
            max_tokens: Maximum tokens in response
            temperature: Sampling temperature
        
        Returns:
            Generated content
        """
        
        if not self.initialized:
            await self.initialize()
        
        try:
            response = self.client.generate_content(
                prompt,
                generation_config={
                    "max_output_tokens": max_tokens,
                    "temperature": temperature,
                }
            )
            
            return response.text
            
        except Exception as e:
            logger.error(f"Gemini content generation failed: {str(e)}")
            raise
    
    async def analyze_image(self, image_path: str, prompt: str) -> str:
        """
        Analyze image using Gemini Vision.
        
        Args:
            image_path: Path to image file
            prompt: Analysis prompt
        
        Returns:
            Analysis result
        """
        
        if not self.initialized:
            await self.initialize()
        
        try:
            from PIL import Image
            
            # Load image
            image = Image.open(image_path)
            
            # Generate analysis
            response = self.client.generate_content([image, prompt])
            
            return response.text
            
        except Exception as e:
            logger.error(f"Image analysis failed: {str(e)}")
            raise
    
    def is_available(self) -> bool:
        """Check if Gemini is available"""
        return self.initialized and self.client is not None
