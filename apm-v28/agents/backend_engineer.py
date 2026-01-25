import logging
from agents.base_agent import BaseAgent

logger = logging.getLogger(__name__)

class BackendEngineerAgent(BaseAgent):
    """
    Phase 2.2 Agent: Implements core logic and data loading.
    """
    def run(self, context: dict) -> dict:
        project_name = context.get("project_name", "")
        spec = context.get("spec_markdown", "")
        on_checkpoint = context.get("on_checkpoint")
        
        prompt = f"""
        ROLE: Backend Engineer.
        PROJECT: {project_name}
        SPEC: {spec}
        TASK: Implement core logic engine and data loading.
        
        MANDATORY:
        1. engine.py: Core algorithm logic. Include 'EXPORTS' docstring.
        2. data_loader.py: ETL logic with robust preprocessing (NaN handling, normalization).
        
        OUTPUT FORMAT (MANDATORY - XML blocks):
        <file name="engine.py">
        # Python code
        </file>
        <file name="data_loader.py">
        # Python code
        </file>
        """
        
        response_text = self.generate_content(prompt, est_tokens=8000, on_checkpoint=on_checkpoint)
        return self._parse_xml_files(response_text)

    def _parse_xml_files(self, text):
        import re
        matches = re.findall(r'<file name="([^"]+)">\s*(.*?)\s*</file>', text, re.DOTALL)
        return {name: content.strip() for name, content in matches}
