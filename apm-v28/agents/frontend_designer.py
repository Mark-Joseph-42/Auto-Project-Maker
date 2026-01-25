import logging
from agents.base_agent import BaseAgent

logger = logging.getLogger(__name__)

class FrontendDesignerAgent(BaseAgent):
    """
    Phase 2.3 Agent: Implements UI code (Streamlit as target for generated projects).
    """
    def run(self, context: dict) -> dict:
        project_name = context.get("project_name", "")
        spec = context.get("spec_markdown", "")
        backend_exports = context.get("backend_exports", "")
        on_checkpoint = context.get("on_checkpoint")
        
        prompt = f"""
        ROLE: Frontend Designer.
        PROJECT: {project_name}
        SPEC: {spec}
        BACKEND EXPORTS:
        {backend_exports}
        
        TASK: Build the Streamlit interface in app.py.
        Include 'How to get started' expander and column mapping UI.
        
        OUTPUT FORMAT (MANDATORY - XML blocks):
        <file name="app.py">
        # Streamlit code
        </file>
        """
        
        response_text = self.generate_content(prompt, est_tokens=6000, on_checkpoint=on_checkpoint)
        return self._parse_xml_files(response_text)

    def _parse_xml_files(self, text):
        import re
        matches = re.findall(r'<file name="([^"]+)">\s*(.*?)\s*</file>', text, re.DOTALL)
        return {name: content.strip() for name, content in matches}
