from typing import Optional
import logging
import google.generativeai as genai

from ..config import settings
from ..exceptions import LLMServiceError

logger = logging.getLogger("llm-service")

class LLMService:
    
    def __init__(self):
        try:
            genai.configure(api_key=settings.GEMINI_API_KEY)
            self.model = genai.GenerativeModel(settings.GEMINI_MODEL or "gemini-pro")
                
        except Exception as e:
            logger.error("Failed to initialize LLM service: %s", e)
            raise LLMServiceError("Failed to initialize LLM service")

    async def analyze_sector(self, sector: str, context: Optional[str] = None) -> str:
        
        try:
            prompt = [
                f"Provide a current market analysis for the {sector} sector, including key insights and trends.",
                "Format your response in markdown with clear sections:",
                "1. Overview",
                "2. Key Trends",
                "3. Opportunities",
                "4. Risks"
            ]
            
            if context:
                prompt.append("\nRecent news context:")
                prompt.append(context)

            response = self.model.generate_content("\n".join(prompt))
            
            return response.text
        except Exception as e:
            logger.error("Failed to generate sector analysis: %s", e)
            raise LLMServiceError()

llm_service = LLMService()