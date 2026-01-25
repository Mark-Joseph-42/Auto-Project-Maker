from google import genai
import logging
from abc import ABC, abstractmethod
import time
import json
import config

logger = logging.getLogger(__name__)

class BaseAgent(ABC):
    """
    Abstract base class for all Gemma3-27b agents.
    Handles rate limiting and JSON extraction.
    Uses the new google.genai unified SDK.
    """
    def __init__(self, tpm_limiter):
        self.api_key = config.GOOGLE_API_KEY
        self.client = genai.Client(api_key=self.api_key)
        self.model_name = config.PRIMARY_MODEL
        self.limiter = tpm_limiter

    @abstractmethod
    def run(self, context: dict) -> dict:
        """Execute the agent's primary task."""
        pass

    def generate_content(self, prompt: str, est_tokens: int = 2000, on_checkpoint=None) -> str:
        """
        Generates content from the LLM with TPM management.
        Uses the new google.genai Client API.
        """
        self.limiter.check_and_wait(est_tokens, on_checkpoint=on_checkpoint)
        
        max_retries = 5
        base_delay = 2
        
        for attempt in range(max_retries):
            try:
                response = self.client.models.generate_content(
                    model=self.model_name,
                    contents=prompt
                )
                
                # Track actual usage
                try:
                    usage = response.usage_metadata.prompt_token_count + response.usage_metadata.candidates_token_count
                    self.limiter.add_usage(usage)
                except:
                    # Fallback usage estimation
                    self.limiter.add_usage(len(prompt) // 4 + len(response.text) // 4)
                
                return response.text
                
            except Exception as e:
                err_msg = str(e)
                if "429" in err_msg or "ResourceExhausted" in err_msg or "RESOURCE_EXHAUSTED" in err_msg:
                    delay = base_delay * (2 ** attempt)
                    logger.warning(f"Quota exceeded. Retrying in {delay}s...")
                    time.sleep(delay)
                else:
                    logger.error(f"LLM Error: {e}")
                    raise e
        
        raise Exception("Max retries exceeded for Gemini API.")

    def extract_json(self, text: str):
        """Surgically extracts JSON from LLM response."""
        try:
            content = text.strip()
            first_brace = content.find('{')
            first_bracket = content.find('[')
            
            start_idx = -1
            if first_brace != -1 and (first_bracket == -1 or first_brace < first_bracket):
                start_idx = first_brace
                end_idx = content.rfind('}') + 1
            elif first_bracket != -1:
                start_idx = first_bracket
                end_idx = content.rfind(']') + 1
            
            if start_idx != -1 and end_idx != 0:
                return json.loads(content[start_idx:end_idx])
            return json.loads(content)
        except Exception as e:
            logger.error(f"JSON Extraction Fail: {e}")
            return None
