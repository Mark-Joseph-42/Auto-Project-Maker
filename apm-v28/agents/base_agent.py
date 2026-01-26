"""
Abstract base class for AI agents with multi-provider LLM support.
"""
import logging
import os
from abc import ABC, abstractmethod
import json
import config
from core.llm_providers import GeminiProvider, OllamaProvider

logger = logging.getLogger(__name__)


def get_provider():
    """
    Factory function to get the configured LLM provider.
    Reads from environment/config to determine which provider to use.
    """
    provider_type = os.getenv("LLM_PROVIDER", "gemini").lower()
    
    if provider_type == "ollama":
        host = os.getenv("OLLAMA_HOST", "http://localhost:11434")
        model = os.getenv("OLLAMA_MODEL", "gemma2:27b")
        return OllamaProvider(host=host, model=model)
    else:
        # Default to Gemini
        api_key = config.GOOGLE_API_KEY
        model = config.PRIMARY_MODEL
        return GeminiProvider(api_key=api_key, model_name=model)


class BaseAgent(ABC):
    """
    Abstract base class for all AI agents.
    Supports multiple LLM backends (Gemini, Ollama).
    Handles rate limiting and JSON extraction.
    """
    
    # Shared provider instance (lazy initialization)
    _provider = None
    
    def __init__(self, tpm_limiter):
        self.limiter = tpm_limiter
        
        # Initialize provider once (shared across all agents)
        if BaseAgent._provider is None:
            BaseAgent._provider = get_provider()
            logger.info(f"Using LLM provider: {BaseAgent._provider.get_name()}")
    
    @property
    def provider(self):
        """Get the shared LLM provider."""
        return BaseAgent._provider
    
    @classmethod
    def reset_provider(cls):
        """Reset provider (useful when config changes)."""
        cls._provider = None

    @abstractmethod
    def run(self, context: dict) -> dict:
        """Execute the agent's primary task."""
        pass

    def generate_content(self, prompt: str, est_tokens: int = 2000, on_checkpoint=None) -> str:
        """
        Generates content from the LLM with TPM management.
        Works with any configured provider (Gemini, Ollama, etc.)
        """
        self.limiter.check_and_wait(est_tokens, on_checkpoint=on_checkpoint)
        
        try:
            response_text = self.provider.generate(prompt, max_tokens=est_tokens * 2)
            
            # Track usage (estimate for non-Gemini providers)
            estimated_usage = len(prompt) // 4 + len(response_text) // 4
            self.limiter.add_usage(estimated_usage)
            
            return response_text
            
        except Exception as e:
            logger.error(f"LLM Error ({self.provider.get_name()}): {e}")
            raise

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
