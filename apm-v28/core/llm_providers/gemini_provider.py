"""
Google Gemini LLM Provider.
"""
import logging
import time
from google import genai
from .base_provider import LLMProvider

logger = logging.getLogger(__name__)


class GeminiProvider(LLMProvider):
    """
    Google Gemini API provider using google.genai SDK.
    """
    
    def __init__(self, api_key: str, model_name: str = "gemma-3-27b-it"):
        self.api_key = api_key
        self.model_name = model_name
        self.client = None
        
        if api_key:
            try:
                self.client = genai.Client(api_key=api_key)
            except Exception as e:
                logger.error(f"Failed to initialize Gemini client: {e}")
    
    def generate(self, prompt: str, max_tokens: int = 4096) -> str:
        """Generate text using Gemini API with retry logic."""
        if not self.client:
            raise RuntimeError("Gemini client not initialized. Check API key.")
        
        max_retries = 5
        base_delay = 2
        
        for attempt in range(max_retries):
            try:
                response = self.client.models.generate_content(
                    model=self.model_name,
                    contents=prompt
                )
                return response.text
                
            except Exception as e:
                err_msg = str(e)
                if "429" in err_msg or "ResourceExhausted" in err_msg or "RESOURCE_EXHAUSTED" in err_msg:
                    delay = base_delay * (2 ** attempt)
                    logger.warning(f"Quota exceeded. Retrying in {delay}s...")
                    time.sleep(delay)
                else:
                    logger.error(f"Gemini API Error: {e}")
                    raise e
        
        raise Exception("Max retries exceeded for Gemini API.")
    
    def get_name(self) -> str:
        return f"Google Gemini ({self.model_name})"
    
    def is_available(self) -> bool:
        return self.client is not None and bool(self.api_key)
    
    def get_usage_metadata(self, response) -> dict:
        """Extract token usage from response."""
        try:
            return {
                "prompt_tokens": response.usage_metadata.prompt_token_count,
                "completion_tokens": response.usage_metadata.candidates_token_count,
                "total_tokens": (
                    response.usage_metadata.prompt_token_count + 
                    response.usage_metadata.candidates_token_count
                )
            }
        except:
            return {"total_tokens": 0}
