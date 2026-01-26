"""
Abstract base class for LLM providers.
"""
from abc import ABC, abstractmethod
import logging

logger = logging.getLogger(__name__)


class LLMProvider(ABC):
    """
    Abstract interface for LLM backends.
    Implementations must provide generate() method.
    """
    
    @abstractmethod
    def generate(self, prompt: str, max_tokens: int = 4096) -> str:
        """
        Generate text completion from the LLM.
        
        Args:
            prompt: The input prompt
            max_tokens: Maximum tokens in response
            
        Returns:
            Generated text response
        """
        pass
    
    @abstractmethod
    def get_name(self) -> str:
        """Return the provider name."""
        pass
    
    @abstractmethod
    def is_available(self) -> bool:
        """Check if the provider is properly configured and available."""
        pass
