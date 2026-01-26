"""
Ollama Local LLM Provider.
"""
import logging
import requests
from .base_provider import LLMProvider

logger = logging.getLogger(__name__)


class OllamaProvider(LLMProvider):
    """
    Ollama local LLM provider.
    Requires Ollama to be running locally.
    """
    
    def __init__(self, host: str = "http://localhost:11434", model: str = "gemma2:27b"):
        self.host = host.rstrip("/")
        self.model = model
        self._available = None  # Cache availability check
    
    def generate(self, prompt: str, max_tokens: int = 4096) -> str:
        """Generate text using local Ollama instance."""
        if not self.is_available():
            raise RuntimeError(
                f"Ollama is not available at {self.host}. "
                "Please ensure Ollama is running and the model is pulled."
            )
        
        try:
            response = requests.post(
                f"{self.host}/api/generate",
                json={
                    "model": self.model,
                    "prompt": prompt,
                    "stream": False,
                    "options": {
                        "num_predict": max_tokens,
                        "temperature": 0.7
                    }
                },
                timeout=300  # 5 minute timeout for long generations
            )
            response.raise_for_status()
            
            result = response.json()
            return result.get("response", "")
            
        except requests.exceptions.ConnectionError:
            raise RuntimeError(
                f"Cannot connect to Ollama at {self.host}. "
                "Please ensure Ollama is running."
            )
        except requests.exceptions.Timeout:
            raise RuntimeError("Ollama request timed out. The model may be too slow.")
        except Exception as e:
            logger.error(f"Ollama API Error: {e}")
            raise
    
    def get_name(self) -> str:
        return f"Ollama ({self.model})"
    
    def is_available(self) -> bool:
        """Check if Ollama is running and model is available."""
        if self._available is not None:
            return self._available
        
        try:
            # Check if Ollama is running
            response = requests.get(f"{self.host}/api/tags", timeout=5)
            if response.status_code != 200:
                self._available = False
                return False
            
            # Check if model is available
            models = response.json().get("models", [])
            model_names = [m.get("name", "") for m in models]
            
            # Check for exact match or prefix match (e.g., "gemma2:27b" matches "gemma2:27b-instruct")
            model_base = self.model.split(":")[0]
            self._available = any(
                self.model in name or model_base in name 
                for name in model_names
            )
            
            if not self._available:
                logger.warning(
                    f"Model '{self.model}' not found in Ollama. "
                    f"Available: {model_names}. "
                    f"Run: ollama pull {self.model}"
                )
            
            return self._available
            
        except requests.exceptions.ConnectionError:
            logger.warning(f"Ollama not running at {self.host}")
            self._available = False
            return False
        except Exception as e:
            logger.warning(f"Error checking Ollama availability: {e}")
            self._available = False
            return False
    
    def list_models(self) -> list:
        """List available models in Ollama."""
        try:
            response = requests.get(f"{self.host}/api/tags", timeout=5)
            if response.status_code == 200:
                models = response.json().get("models", [])
                return [m.get("name", "") for m in models]
        except:
            pass
        return []
