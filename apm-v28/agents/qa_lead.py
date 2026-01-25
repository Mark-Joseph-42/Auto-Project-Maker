import logging
from agents.base_agent import BaseAgent

logger = logging.getLogger(__name__)

class QALeadAgent(BaseAgent):
    """
    Phase 3 Agent: Validates and repairs generated code.
    """
    def run(self, context: dict) -> dict:
        filename = context.get("filename", "")
        code = context.get("code", "")
        error_msg = context.get("error_msg", "")
        available_exports = context.get("available_exports", "")
        on_checkpoint = context.get("on_checkpoint")
        
        prompt = f"""
        ROLE: QA Lead (Repair Specialist).
        TASK: Fix the code in {filename} based on the error.
        
        BROKEN CODE:
        ```python
        {code}
        ```
        
        ERROR:
        {error_msg}
        
        AVAILABLE EXPORTS FOR IMPORTS:
        {available_exports}
        
        Return ONLY the full corrected code for {filename} without markdown fences.
        """
        
        response_text = self.generate_content(prompt, est_tokens=4000, on_checkpoint=on_checkpoint)
        return {filename: response_text.replace("```python", "").replace("```", "").strip()}
